"""
Verificador Formal (Model Checking CTL e Auditoria STRIPS/Prolog) do Modelo BDI.
Modela o sistema de transições finito (Estrutura de Kripke) das regras de deliberação
do SelfHealingOrchestrator e verifica exaustivamente invariantes de segurança (AG)
e terminação finita (AF), além da consistência estrutural de operadores_planejador.pl.
"""

import json
import re
import sys
from collections import deque
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Dict, Set, Tuple, List, Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import MAX_HEALING_ATTEMPTS, MIN_HEALING_CONFIDENCE, PRODUCT_DIR, TRACEABILITY_MATRIX_PATH


@dataclass(frozen=True)
class BDIState:
    """Estado abstrato na estrutura de Kripke do ciclo BDI de autocura."""
    phase: str
    attempt: int
    verdict: str               # SCRIPT_DEFECT | SYSTEM_BUG | DIAGNOSIS_ERROR
    confidence_ok: bool
    static_ok_1: bool
    empirical_ok_1: bool
    static_ok_2: bool
    empirical_ok_2: bool
    other_bug_present: bool
    healer_invoked: bool
    committed: bool
    system_bug_recorded: bool
    pipeline_passed: bool
    decision: str              # NONE | PROMOTE | HOLD | ROLLBACK


class BDIKripkeModelChecker:
    """
    Model Checker explícito em espaço de estados para propriedades CTL (AG, AF, EF)
    das regras de deliberação do SelfHealingOrchestrator.
    """

    TERMINAL_PHASES = {"TERMINAL_PROMOTE", "TERMINAL_HOLD", "TERMINAL_ROLLBACK"}

    def __init__(
        self,
        max_attempts: int = MAX_HEALING_ATTEMPTS,
        min_confidence: float = MIN_HEALING_CONFIDENCE
    ):
        self.max_attempts = max_attempts
        self.min_confidence = min_confidence
        self.states: Set[BDIState] = set()
        self.initial_states: Set[BDIState] = set()
        self.transitions: Dict[BDIState, Set[BDIState]] = {}
        self._build_kripke_structure()

    def _next_states(self, s: BDIState) -> Set[BDIState]:
        """Relação de transição R derivada exatamente da semântica de orchestrator.py."""
        p = s.phase

        if p in self.TERMINAL_PHASES:
            return {s}  # Auto-laço absorvente em estados terminais

        if p == "IDLE":
            return {BDIState(**{**s.__dict__, "phase": "DIAGNOSE"})}

        if p == "DIAGNOSE":
            if s.verdict == "SYSTEM_BUG":
                return {BDIState(**{**s.__dict__, "phase": "VETO_BUG", "system_bug_recorded": True})}
            if s.verdict == "DIAGNOSIS_ERROR":
                return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}
            if not s.confidence_ok:
                return {BDIState(**{**s.__dict__, "phase": "HOLD_LOW_CONF"})}
            return {BDIState(**{**s.__dict__, "phase": "HEAL_ATTEMPT_1", "attempt": 1, "healer_invoked": True})}

        if p == "VETO_BUG":
            return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}

        if p == "HOLD_LOW_CONF":
            return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}

        if p == "HEAL_ATTEMPT_1":
            return {BDIState(**{**s.__dict__, "phase": "VERIFY_STATIC_1"})}

        if p == "VERIFY_STATIC_1":
            if not s.static_ok_1:
                if self.max_attempts >= 2:
                    return {BDIState(**{**s.__dict__, "phase": "HEAL_ATTEMPT_2", "attempt": 2, "healer_invoked": True})}
                return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}
            return {BDIState(**{**s.__dict__, "phase": "VERIFY_EMPIRICAL_1"})}

        if p == "VERIFY_EMPIRICAL_1":
            if s.empirical_ok_1:
                return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE", "committed": True})}
            if self.max_attempts >= 2:
                return {BDIState(**{**s.__dict__, "phase": "HEAL_ATTEMPT_2", "attempt": 2, "healer_invoked": True})}
            return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}

        if p == "HEAL_ATTEMPT_2":
            return {BDIState(**{**s.__dict__, "phase": "VERIFY_STATIC_2"})}

        if p == "VERIFY_STATIC_2":
            if not s.static_ok_2:
                # Guardrail rejeitado: last_healed_code = None -> não vai para PR nem commit
                return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}
            return {BDIState(**{**s.__dict__, "phase": "VERIFY_EMPIRICAL_2"})}

        if p == "VERIFY_EMPIRICAL_2":
            if s.empirical_ok_2:
                return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE", "committed": True})}
            return {BDIState(**{**s.__dict__, "phase": "FINALIZE_GOVERNANCE"})}

        if p == "FINALIZE_GOVERNANCE":
            has_any_bug = s.system_bug_recorded or s.other_bug_present
            if s.committed and not has_any_bug:
                return {BDIState(**{**s.__dict__, "phase": "TERMINAL_PROMOTE", "pipeline_passed": True, "decision": "PROMOTE"})}
            if s.committed and has_any_bug:
                return {BDIState(**{**s.__dict__, "phase": "TERMINAL_HOLD", "pipeline_passed": False, "decision": "HOLD"})}
            # Caso não tenha sido comitado: candidato pendente válido (se última estática passou) vai para HOLD;
            # violação estática, SYSTEM_BUG ou erro de confiança baixa permanece bloqueado em ROLLBACK/HOLD sem auto-merge.
            if s.verdict == "SCRIPT_DEFECT" and not s.confidence_ok:
                return {BDIState(**{**s.__dict__, "phase": "TERMINAL_HOLD", "pipeline_passed": False, "decision": "HOLD"})}
            if s.verdict == "SCRIPT_DEFECT" and s.confidence_ok and s.static_ok_2:
                return {BDIState(**{**s.__dict__, "phase": "TERMINAL_HOLD", "pipeline_passed": False, "decision": "HOLD"})}
            return {BDIState(**{**s.__dict__, "phase": "TERMINAL_ROLLBACK", "pipeline_passed": False, "decision": "ROLLBACK"})}

        raise ValueError(f"Fase BDI desconhecida: {p}")

    def _build_kripke_structure(self) -> None:
        env_space = product(
            ["SCRIPT_DEFECT", "SYSTEM_BUG", "DIAGNOSIS_ERROR"],
            [False, True],  # confidence_ok
            [False, True],  # static_ok_1
            [False, True],  # empirical_ok_1
            [False, True],  # static_ok_2
            [False, True],  # empirical_ok_2
            [False, True],  # other_bug_present
        )
        queue: deque[BDIState] = deque()
        for verdict, conf_ok, s1, e1, s2, e2, other_bug in env_space:
            init = BDIState(
                phase="IDLE",
                attempt=0,
                verdict=verdict,
                confidence_ok=conf_ok,
                static_ok_1=s1,
                empirical_ok_1=e1,
                static_ok_2=s2,
                empirical_ok_2=e2,
                other_bug_present=other_bug,
                healer_invoked=False,
                committed=False,
                system_bug_recorded=False,
                pipeline_passed=False,
                decision="NONE",
            )
            self.initial_states.add(init)
            if init not in self.states:
                self.states.add(init)
                queue.append(init)

        while queue:
            curr = queue.popleft()
            nxts = self._next_states(curr)
            self.transitions[curr] = nxts
            for nxt in nxts:
                if nxt not in self.states:
                    self.states.add(nxt)
                    queue.append(nxt)

    def check_ag(self, predicate: Callable[[BDIState], bool]) -> Tuple[bool, List[BDIState]]:
        """Verifica AG(predicate): verdadeiro em todos os estados alcançáveis."""
        violations = [s for s in self.states if not predicate(s)]
        return len(violations) == 0, violations

    def check_af(self, predicate: Callable[[BDIState], bool]) -> Tuple[bool, List[BDIState]]:
        """Verifica AF(predicate) por ponto fixo reverso na estrutura finita."""
        sat = {s for s in self.states if predicate(s)}
        changed = True
        while changed:
            changed = False
            for s in self.states:
                if s not in sat:
                    succ = self.transitions[s]
                    if succ and all(nxt in sat for nxt in succ):
                        sat.add(s)
                        changed = True
        failed_inits = [s for s in self.initial_states if s not in sat]
        return len(failed_inits) == 0, failed_inits

    def max_depth_to_terminal(self) -> int:
        """Calcula o maior caminho acíclico até atingir um estado terminal."""
        memo: Dict[BDIState, int] = {}

        def dfs(s: BDIState) -> int:
            if s.phase in self.TERMINAL_PHASES:
                return 0
            if s in memo:
                return memo[s]
            depth = 1 + max(dfs(nxt) for nxt in self.transitions[s])
            memo[s] = depth
            return depth

        return max(dfs(s) for s in self.initial_states)

    def verify_all_properties(self) -> Dict[str, Any]:
        """Executa todas as 5 propriedades formais CTL do modelo BDI."""
        p1_ok, p1_v = self.check_ag(
            lambda s: not ((s.system_bug_recorded or s.other_bug_present) and (s.decision == "PROMOTE" or s.pipeline_passed))
        )
        p2_ok, p2_v = self.check_ag(
            lambda s: not (s.verdict == "SYSTEM_BUG" and s.healer_invoked)
        )
        # Se a tentativa final falhou nos guardrails estáticos sem commit válido anterior, nunca é comitada ou promovida
        p3_ok, p3_v = self.check_ag(
            lambda s: not (
                s.verdict == "SCRIPT_DEFECT"
                and not s.static_ok_1
                and not s.static_ok_2
                and (s.committed or s.decision == "PROMOTE")
            )
        )
        p4_ok, p4_v = self.check_ag(
            lambda s: not (
                s.verdict == "SCRIPT_DEFECT"
                and not s.confidence_ok
                and (s.healer_invoked or s.decision == "PROMOTE")
            )
        )
        p5_ok, p5_v = self.check_af(lambda s: s.phase in self.TERMINAL_PHASES)
        p6_bound_ok, p6_v = self.check_ag(lambda s: s.attempt <= self.max_attempts)
        deadlocks = [s for s in self.states if not self.transitions.get(s)]

        results = {
            "initial_states_count": len(self.initial_states),
            "reachable_states_count": len(self.states),
            "transitions_count": sum(len(v) for v in self.transitions.values()),
            "max_steps_to_terminal": self.max_depth_to_terminal(),
            "deadlock_count": len(deadlocks),
            "properties": {
                "P1_OptionA_Safety": {"passed": p1_ok, "violations": len(p1_v)},
                "P2_BugVeto_NoHealing": {"passed": p2_ok, "violations": len(p2_v)},
                "P3_AntiMutilation_NoPromote": {"passed": p3_ok, "violations": len(p3_v)},
                "P4_ConfidenceGuard_NoHeal": {"passed": p4_ok, "violations": len(p4_v)},
                "P5_BoundedTermination_AF": {"passed": p5_ok, "violations": len(p5_v)},
                "P6_AttemptBound_Invariant": {"passed": p6_bound_ok, "violations": len(p6_v)},
            },
        }
        results["all_passed"] = (
            results["deadlock_count"] == 0
            and all(prop["passed"] for prop in results["properties"].values())
        )
        return results


def _split_top_level_terms(text: str) -> List[str]:
    """Separa termos de uma lista/tupla Prolog respeitando parênteses e colchetes."""
    terms: List[str] = []
    depth = 0
    current: List[str] = []
    for ch in text:
        if ch in ("(", "["):
            depth += 1
        elif ch in (")", "]"):
            depth -= 1
        elif ch == "," and depth == 0:
            terms.append("".join(current).strip())
            current = []
            continue
        current.append(ch)
    if current:
        terms.append("".join(current).strip())
    return [t for t in terms if t]


def _extract_prolog_list(text: str, start_bracket: int) -> Tuple[str, int]:
    depth = 0
    i = start_bracket
    while i < len(text):
        if text[i] == "[":
            depth += 1
        elif text[i] == "]":
            depth -= 1
            if depth == 0:
                return text[start_bracket + 1:i], i + 1
        i += 1
    return text[start_bracket + 1:], len(text)


def audit_strips_prolog(
    pl_path: Path = PRODUCT_DIR / "planner" / "operadores_planejador.pl",
    matrix_path: Path = TRACEABILITY_MATRIX_PATH
) -> Dict[str, Any]:
    """
    Audita consistência estrutural dos operadores STRIPS em operadores_planejador.pl
    e sua cobertura contra traceability_matrix.json.
    """
    pl_text = pl_path.read_text(encoding="utf-8")
    dynamic_preds = re.findall(r"^:-\s*dynamic\s+([a-z_][a-zA-Z0-9_]*)/(\d+)\.", pl_text, re.MULTILINE)
    dynamic_map = {name: int(arity) for name, arity in dynamic_preds}

    operators: List[Dict[str, Any]] = []
    structural_issues: List[str] = []

    for match in re.finditer(r"operador\(([a-z_][a-zA-Z0-9_]*)\(([^)]*)\)\s*,", pl_text):
        op_name = match.group(1)
        pos = match.end()
        lists: List[List[str]] = []
        for _ in range(3):
            b_idx = pl_text.find("[", pos)
            if b_idx == -1:
                break
            inner, pos = _extract_prolog_list(pl_text, b_idx)
            lists.append(_split_top_level_terms(inner))

        if len(lists) != 3:
            structural_issues.append(f"Operador '{op_name}' não possui tripla [Pre, Add, Del] válida.")
            continue

        pre, add_list, del_list = lists
        if not pre or not add_list:
            structural_issues.append(f"Operador '{op_name}' possui Pre ou Add vazio.")

        overlap = set(add_list) & set(del_list)
        if overlap:
            structural_issues.append(f"Operador '{op_name}' possui contradição idêntica em Add e Del: {overlap}")

        operators.append({
            "name": op_name,
            "pre_count": len(pre),
            "add_count": len(add_list),
            "del_count": len(del_list),
        })

    matrix_data = json.loads(matrix_path.read_text(encoding="utf-8"))
    mappings = matrix_data.get("test_mappings", {})
    mapped_us = sum(len(v.get("user_stories", [])) for v in mappings.values())
    mapped_strips = sum(len(v.get("strips_operators", [])) for v in mappings.values())
    mapped_reqs = sum(len(v.get("requirements", [])) for v in mappings.values())

    return {
        "dynamic_predicates_declared": len(dynamic_preds),
        "dynamic_predicates_unique": len(dynamic_map),
        "operators_parsed": len(operators),
        "structural_issues": structural_issues,
        "matrix_suites": len(mappings),
        "matrix_user_stories": mapped_us,
        "matrix_strips_files": mapped_strips,
        "matrix_requirements": mapped_reqs,
        "all_valid": len(structural_issues) == 0 and len(operators) == 27,
    }


if __name__ == "__main__":
    mc = BDIKripkeModelChecker()
    bdi_report = mc.verify_all_properties()
    strips_report = audit_strips_prolog()
    print(json.dumps({"bdi_model_checking": bdi_report, "strips_prolog_audit": strips_report}, indent=2, ensure_ascii=False))
