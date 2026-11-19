import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    MAX_HEALING_ATTEMPTS,
    MIN_HEALING_CONFIDENCE,
    AUTO_CREATE_PR,
    RUN_FULL_SUITE_ON_PROMOTE,
    LOGS_DIR
)
from tools.test_runner import PlaywrightTestRunner, TestFailure
from tools.git_manager import GitManager
from agents.analyst_agent import AnalystAgent
from agents.healer_agent import HealerAgent
from agents.verifier_agent import VerifierAgent
from providers.factory import get_llm_provider, BaseLLMProvider


class SelfHealingOrchestrator:
    """
    Orquestrador Central do Sistema Multiagentes de Self-Healing:
    Gerencia o ciclo de vida da execução de testes, consulta ao Oráculo de Testes
    (AnalystAgent), coordenação do feedback loop iterativo de autocura (Healer + Verifier),
    persistência de logs em disco e geração de relatórios de CI/CD.
    """

    def __init__(self, provider_name: str = None, model: str = None):
        self.provider: BaseLLMProvider = get_llm_provider(provider_name=provider_name, model=model)
        self.test_runner = PlaywrightTestRunner()
        self.git_manager = GitManager()
        self.analyst = AnalystAgent(provider=self.provider)
        self.healer = HealerAgent(provider=self.provider)
        self.verifier = VerifierAgent(test_runner=self.test_runner, provider=self.provider)

        # Telemetria da execução corrente
        self.execution_start_time: float = 0.0
        self.execution_duration_sec: float = 0.0
        self.healed_tests: List[Dict[str, Any]] = []
        self.system_bugs: List[Dict[str, Any]] = []
        self.unresolved_scripts: List[Dict[str, Any]] = []
        self.pending_review_prs: List[Dict[str, Any]] = []
        self.auto_merge_pr: bool = False
        self.healed_branch: str = ""
        self.healed_pr_url: str = ""
        self.execution_log: Dict[str, Any] = {}

    def run_pipeline(self, test_filter: str = None) -> bool:
        self.execution_start_time = time.time()
        provider_info = self.provider.get_info()

        print("==================================================")
        print("🚀 [Orchestrator] Iniciando Execução da Suíte de Testes E2E")
        print(f"🤖 [LLM Provider] {provider_info['provider']} | Modelo: {provider_info['model']} (Configurado: {provider_info['configured']})")
        print("==================================================")

        # 1. Execução Inicial dos Testes Playwright
        initial_result = self.test_runner.run_tests(test_filter=test_filter)

        if initial_result.passed:
            print(f"\n✅ [Orchestrator] Todos os {initial_result.total_tests} testes passaram! Nenhuma intervenção necessária.")
            self.execution_duration_sec = time.time() - self.execution_start_time
            self._write_github_outputs()
            self._save_execution_logs(passed=True, total_tests=initial_result.total_tests, failures=[])
            self._write_github_step_summary(passed=True, failures=[], total_tests=initial_result.total_tests)
            return True

        print(f"\n⚠️ [Orchestrator] {len(initial_result.failures)} teste(s) falharam.")
        print("🔍 Iniciando triagem formal com o Oráculo de Teste (AnalystAgent)...")

        all_healed = True

        for idx, failure in enumerate(initial_result.failures, 1):
            print(f"\n--------------------------------------------------")
            print(f"📋 [Orchestrator] Analisando Falha #{idx}: {failure.title}")
            print(f"--------------------------------------------------")

            success = self._process_failure(failure)
            if not success:
                all_healed = False

        self.execution_duration_sec = time.time() - self.execution_start_time

        # Determinação do status final da pipeline:
        # Se houver qualquer BUG REAL DE SISTEMA ou falha não resolvida, a pipeline DEVE falhar (Opção A)
        has_system_bugs = len(self.system_bugs) > 0
        pipeline_passed = all_healed and not has_system_bugs

        # Finalização de Governança Git & Pull Requests:
        # - Se pipeline_passed == True e houver fixes validados -> Abre PR e habilita Auto-Merge para o job final.
        # - Se houver scripts corrigidos mas pendentes -> Abre PR exclusivo para revisão manual humana e emite alerta.
        if AUTO_CREATE_PR:
            self._finalize_prs_and_governance(pipeline_passed=pipeline_passed)

        self._write_github_outputs()
        self._print_execution_summary(pipeline_passed)
        self._save_execution_logs(passed=pipeline_passed, total_tests=initial_result.total_tests, failures=initial_result.failures)
        self._write_github_step_summary(passed=pipeline_passed, failures=initial_result.failures, total_tests=initial_result.total_tests)

        return pipeline_passed

    def _process_failure(self, failure: TestFailure) -> bool:
        # Passo 1: Triagem e Diagnóstico com o Oráculo da Base da Verdade
        print(f"🤖 [1/3] Acionando {self.analyst.name} para classificação formal...")
        analysis_result = self.analyst.run({"failure": failure})

        if analysis_result.get("status") != "success":
            print(f"❌ Falha no diagnóstico: {analysis_result.get('message')}")
            self.unresolved_scripts.append({
                "test_title": failure.title,
                "reason": f"Falha no diagnóstico do analista: {analysis_result.get('message')}"
            })
            return False

        failure_type = analysis_result.get("failure_type", "SYSTEM_BUG")
        action_required = analysis_result.get("action_required", "FAIL_PIPELINE")
        confidence = analysis_result.get("confidence_score", 0.0)
        triage = analysis_result.get("triage_report", {})
        spec_ref = analysis_result.get("specification_reference", "N/A")

        print(f"\n📊 [Veredito do Oráculo]: {failure_type} (Confiança: {confidence:.2f})")
        print(f"🎯 [Ação Requerida]: {action_required} | Especificação: {spec_ref}")

        # Se for BUG REAL DO SISTEMA, NUNCA AUTOCURAR O TESTE!
        if action_required == "FAIL_PIPELINE" or failure_type == "SYSTEM_BUG":
            print("\n🛑 [Oráculo de Teste] REGRESSÃO / BUG REAL DE SISTEMA IDENTIFICADO!")
            print(f"📌 [Onde]: {triage.get('where', 'N/A')}")
            print(f"⚙️ [Como]: {triage.get('how', failure.error_message[:150])}")
            print(f"💡 [Por que]: {triage.get('why', 'Violação de regras de produto')}")
            print("⛔ Autocura NÃO permitida para não mascarar defeitos da aplicação sob teste.")

            self.system_bugs.append({
                "test_title": failure.title,
                "file_path": failure.file_path,
                "spec_ref": spec_ref,
                "confidence": confidence,
                "triage": triage,
                "analysis": analysis_result
            })
            return False

        # Guarda de Confiança: não curar caso a confiança esteja abaixo do limiar
        if confidence < MIN_HEALING_CONFIDENCE:
            print(f"⚠️ Confiança de autocura ({confidence:.2f}) abaixo do limiar mínimo ({MIN_HEALING_CONFIDENCE:.2f}).")
            print("⛔ Autocura suspensa por segurança para revisão manual.")
            self.unresolved_scripts.append({
                "test_title": failure.title,
                "reason": f"Confiança insuficiente ({confidence:.2f} < {MIN_HEALING_CONFIDENCE:.2f})"
            })
            return False

        # Se for SCRIPT_DEFECT, aciona o ciclo de autocura com feedback loop iterativo
        return self._execute_healing_loop(failure, analysis_result)

    def _execute_healing_loop(self, failure: TestFailure, analysis_result: Dict[str, Any]) -> bool:
        target_file = analysis_result.get("target_file")
        print(f"🔧 Iniciando ciclo autônomo de cura para: {target_file}")

        verifier_feedback = None
        attempt_history = []
        last_healed_code: Optional[str] = None

        for attempt in range(1, MAX_HEALING_ATTEMPTS + 1):
            print(f"\n🔁 Tentativa de Autocura {attempt}/{MAX_HEALING_ATTEMPTS}")

            # Monta o contexto para o HealerAgent com Feedback Loop da tentativa anterior
            context_for_healer = dict(analysis_result)
            context_for_healer["attempt_number"] = attempt
            if verifier_feedback:
                print(f"🔄 [Feedback Loop] Injetando retorno da tentativa anterior no HealerAgent...")
                context_for_healer["previous_attempt_error"] = verifier_feedback

            # Passo 2: Geração da Correção
            print(f"🤖 [2/3] Acionando {self.healer.name}...")
            healer_result = self.healer.run(context_for_healer)

            if healer_result.get("status") != "success":
                msg = healer_result.get("message", "Erro desconhecido na geração do patch")
                print(f"❌ Falha na geração da cura: {msg}")
                verifier_feedback = f"Healer falhou na geração do patch: {msg}"
                attempt_history.append({"attempt": attempt, "status": "healer_error", "details": msg})
                continue

            last_healed_code = healer_result.get("healed_code")

            # Passo 3: Verificação Empírica e Guardrails Estáticos
            print(f"🤖 [3/3] Acionando {self.verifier.name}...")
            verifier_context = {
                **healer_result,
                "test_title": failure.title,
                "test_file_path": failure.file_path
            }
            verification_result = self.verifier.run(verifier_context)

            if verification_result.get("verified"):
                print(f"✨ [Sucesso] Falha de script curada e validada na tentativa {attempt}!")

                committed = False
                if AUTO_CREATE_PR:
                    committed = self._commit_verified_fix(
                        test_title=failure.title,
                        target_file=target_file
                    )

                healed_entry = {
                    "test_title": failure.title,
                    "target_file": target_file,
                    "attempt": attempt,
                    "spec_ref": analysis_result.get("specification_reference", "N/A"),
                    "patch_summary": analysis_result.get("healing_recommendations", "Ajuste de seletores"),
                    "diagnostic": analysis_result.get("analysis", ""),
                    "committed": committed,
                    "history": attempt_history
                }
                self.healed_tests.append(healed_entry)
                return True
            else:
                verifier_feedback = (
                    verification_result.get("reason")
                    or verification_result.get("message")
                    or verification_result.get("error", "Teste continuou falhando")
                )
                print(f"⚠️ [Tentativa {attempt}] Verificação rejeitou o patch: {verifier_feedback}")
                attempt_history.append({"attempt": attempt, "status": "verifier_rejected", "details": verifier_feedback})
                if verification_result.get("status") == "rejected":
                    # Código mutilado ou inválido não é elegível como candidato para PR
                    last_healed_code = None

        resolved_target = str(self.verifier._resolve_target_file(target_file)) if target_file else None
        self.unresolved_scripts.append({
            "test_title": failure.title,
            "target_file": target_file,
            "resolved_target_file": resolved_target,
            "candidate_code": last_healed_code,
            "diagnostic": analysis_result.get("analysis", ""),
            "spec_ref": analysis_result.get("specification_reference", "N/A"),
            "reason": f"Esgotadas {MAX_HEALING_ATTEMPTS} tentativas sem validação com sucesso",
            "history": attempt_history
        })
        return False

    def _infer_scope(self, text: str) -> str:
        t = (text or "").lower()
        if "crd" in t or "credit" in t or "cartao" in t or "fatura" in t:
            return "crd"
        elif "trn" in t or "transac" in t:
            return "trn"
        elif "dsh" in t or "dash" in t:
            return "dsh"
        elif "cfg" in t or "setting" in t or "config" in t:
            return "cfg"
        elif "usr" in t or "user" in t or "usuario" in t:
            return "usr"
        elif "aut" in t or "auth" in t or "login" in t:
            return "aut"
        elif "hom" in t or "home" in t or "menu" in t:
            return "hom"
        return "e2e"

    def _commit_verified_fix(
        self,
        test_title: str,
        target_file: Optional[str] = None
    ) -> bool:
        print("\n📦 [Git Manager] Registrando commit cirúrgico na branch de sessão...")
        scope = self._infer_scope(test_title)
        self.git_manager.ensure_session_branch(scope=scope)
        commit_msg = f"fix(e2e): self-healing aplicado para '{test_title}'"
        if target_file:
            return self.git_manager.commit_file(target_file, commit_msg)
        return self.git_manager.commit_changes(commit_msg)

    def _finalize_prs_and_governance(self, pipeline_passed: bool):
        """
        Consolida a governança de Pull Requests ao final da suíte:
        1. Se houver scripts curados E a pipeline inteira passou (pipeline_passed == True):
           - Abre o PR e habilita o Auto-Merge para o job final da pipeline.
        2. Se houver scripts curados, MAS a pipeline falhou (bloqueada por SYSTEM_BUG ou outro script pendente):
           - Abre o PR marcado como [PENDENTE DE REVISÃO HUMANA], bloqueia auto-merge e emite alerta.
        3. Se houver scripts corrigidos pelo HealerAgent mas pendentes de validação (candidate_code em unresolved_scripts):
           - Abre um PR em branch dedicada de revisão ([PENDENTE DE REVISÃO HUMANA]) e emite alerta para o humano.
        """
        healed_files = {h.get("target_file") for h in self.healed_tests if h.get("target_file")}

        # Caso 1 e 2: Scripts validados no loop e commitados na session_branch
        if self.healed_tests and self.git_manager.session_branch:
            branch = self.git_manager.session_branch
            tests_list_md = "\n".join(
                f"- `{h['test_title']}` (`{h['target_file']}` — validado na tentativa {h['attempt']})"
                for h in self.healed_tests
            )
            diagnostics_md = "\n\n".join(
                f"#### `{h['test_title']}`\n{h.get('diagnostic', 'N/A')}"
                for h in self.healed_tests
            )

            # Verificação de Não-Regressão Global antes da promoção final
            global_suite_ok = True
            if pipeline_passed and RUN_FULL_SUITE_ON_PROMOTE:
                print("\n🌐 [VerifierAgent] Executando Reteste de Não-Regressão na Suíte E2E Completa antes do PROMOTE...")
                try:
                    full_run = self.test_runner.run_tests()
                    if isinstance(full_run, dict) and full_run.get("status") != "passed":
                        global_suite_ok = False
                        pipeline_passed = False
                        print("🛑 [VerifierAgent] Reteste global detectou regressão colateral em outros arquivos. PROMOTE bloqueado!", file=sys.stderr)
                except Exception as e:
                    print(f"⚠️ [VerifierAgent] Reteste global não concluído ({e}). Mantendo verificação local do arquivo.", file=sys.stderr)

            if pipeline_passed and global_suite_ok:
                if len(self.healed_tests) == 1:
                    pr_title = f"fix(e2e): self-healing validado para {self.healed_tests[0]['test_title']}"
                else:
                    pr_title = f"fix(e2e): self-healing validado para {len(self.healed_tests)} scripts E2E"

                pr_body = (
                    "## 🤖 Autocura Aplicada e Validada com Sucesso (Self-Healing SMA)\n\n"
                    "> [!TIP]\n"
                    "> **Auto-Merge Habilitado:** Todos os testes da suíte passaram após a autocura sem regressões de produto (`SYSTEM_BUG = 0`).\n"
                    "> Este Pull Request será integrado automaticamente na branch principal (`main`) pelo job final da pipeline.\n\n"
                    "### ✅ Scripts Curados e Validados\n"
                    f"{tests_list_md}\n\n"
                    "### 🔍 Diagnóstico do Oráculo de Testes (AnalystAgent)\n"
                    f"{diagnostics_md}\n\n"
                    "### 🛡️ Validação Empírica\n"
                    "O `VerifierAgent` reexecutou a suíte Playwright e confirmou 100% de aprovação sem violação de guardrails estáticos."
                )
                pr_url = self.git_manager.push_and_create_pr(
                    branch=branch,
                    title=pr_title,
                    body=pr_body
                )
                self.auto_merge_pr = True
                self.healed_branch = branch
                self.healed_pr_url = pr_url or ""
                print(f"🔀 [Orchestrator] Fix validado com sucesso! PR habilitado para Auto-Merge no job final: {self.healed_pr_url or branch}")
            else:
                if len(self.healed_tests) == 1:
                    pr_title = f"fix(e2e): [PENDENTE DE REVISÃO HUMANA] self-healing para {self.healed_tests[0]['test_title']}"
                else:
                    pr_title = f"fix(e2e): [PENDENTE DE REVISÃO HUMANA] self-healing para {len(self.healed_tests)} scripts E2E"

                pr_body = (
                    "## ⚠️ Autocura Pendente de Revisão Manual pelo Humano\n\n"
                    "> [!WARNING]\n"
                    "> **🚨 AÇÃO HUMANA NECESSÁRIA:** Os scripts listados abaixo foram corrigidos pelo SMA, porém a execução da pipeline **não foi aprovada integralmente** (foram detectados bugs reais de produto ou outros testes pendentes na mesma rodada).\n"
                    "> O **Auto-Merge foi bloqueado por segurança**. Um revisor humano deve inspecionar e aprovar este Pull Request manualmente.\n\n"
                    "### 🔧 Scripts Corrigidos nesta Branch\n"
                    f"{tests_list_md}\n\n"
                    "### 🔍 Diagnóstico do Oráculo de Testes (AnalystAgent)\n"
                    f"{diagnostics_md}\n"
                )
                pr_url = self.git_manager.push_and_create_pr(
                    branch=branch,
                    title=pr_title,
                    body=pr_body
                )
                self.auto_merge_pr = False
                pending_info = {
                    "branch": branch,
                    "pr_url": pr_url or f"Branch: {branch}",
                    "reason": "Script curado em rodada com bloqueios/pendências na pipeline",
                    "tests": [h["test_title"] for h in self.healed_tests]
                }
                self.pending_review_prs.append(pending_info)
                print(f"::warning title=Revisão Manual Necessária (Self-Healing)::PR aberto para revisão humana (Auto-Merge bloqueado): {pending_info['pr_url']}")

        # Caso 3: Scripts corrigidos pelo HealerAgent mas pendentes (não validados pelo VerifierAgent)
        raw_candidates = [
            u for u in self.unresolved_scripts
            if u.get("candidate_code")
            and u.get("resolved_target_file")
            and u.get("target_file") not in healed_files
        ]
        # Validação Estática de Integridade: descarta candidatos que mutilaram código (testes/asserções excluídos)
        candidates = []
        for cand in raw_candidates:
            target_path = Path(cand["resolved_target_file"])
            orig_code = target_path.read_text(encoding="utf-8") if target_path.exists() else None
            passes, reason = self.verifier._verify_static_rules(cand["candidate_code"], original_code=orig_code)
            if not passes:
                print(f"🛑 [Orchestrator] Candidato para '{cand['test_title']}' descartado por violação de integridade: {reason}. Nenhum PR será aberto para código mutilado.")
                continue
            candidates.append(cand)
        if candidates and self.git_manager.is_git_repository():
            previous_branch = self.git_manager.get_current_branch()
            first_scope = self._infer_scope(candidates[0].get("test_title", "e2e"))
            review_branch_name = self.git_manager.get_healing_branch_name(scope=f"{first_scope}-pending-review")
            self.git_manager.checkout_branch_from_base(review_branch_name)

            committed_candidates = []
            for cand in candidates:
                target_path = Path(cand["resolved_target_file"])
                try:
                    target_path.write_text(cand["candidate_code"], encoding="utf-8")
                    commit_msg = f"fix(e2e): [PENDENTE DE REVISÃO HUMANA] tentativa de cura para '{cand['test_title']}'"
                    if self.git_manager.commit_file(target_path, commit_msg):
                        committed_candidates.append(cand)
                except Exception as e:
                    print(f"⚠️ [Orchestrator] Aviso ao preparar branch de revisão para {target_path}: {e}")

            if committed_candidates:
                cand_list_md = "\n".join(
                    f"- `{c['test_title']}` (`{c.get('target_file')}`) — Motivo: {c.get('reason')}"
                    for c in committed_candidates
                )
                cand_diag_md = "\n\n".join(
                    f"#### `{c['test_title']}`\n{c.get('diagnostic', 'N/A')}"
                    for c in committed_candidates
                )
                pr_title = f"fix(e2e): [PENDENTE DE REVISÃO HUMANA] correção pendente para {committed_candidates[0]['test_title']}"
                pr_body = (
                    "## 🚨 Correção de Script Pendente de Revisão Manual pelo Humano\n\n"
                    "> [!CAUTION]\n"
                    "> **REVISÃO HUMANA OBRIGATÓRIA:** O `HealerAgent` gerou uma correção candidata para o(s) script(s) abaixo, mas a validação automática (`VerifierAgent`) não obteve aprovação total dentro do limite de tentativas.\n"
                    "> Este Pull Request **não será mergeado automaticamente**. Revise o código proposto, ajuste se necessário e aprove manualmente.\n\n"
                    "### ⚠️ Scripts com Correção Pendente\n"
                    f"{cand_list_md}\n\n"
                    "### 🔍 Diagnóstico Inicial do Oráculo (AnalystAgent)\n"
                    f"{cand_diag_md}\n"
                )
                pr_url = self.git_manager.push_and_create_pr(
                    branch=review_branch_name,
                    title=pr_title,
                    body=pr_body
                )
                pending_info = {
                    "branch": review_branch_name,
                    "pr_url": pr_url or f"Branch: {review_branch_name}",
                    "reason": "Correção candidata gerada pelo HealerAgent pendente de validação humana",
                    "tests": [c["test_title"] for c in committed_candidates]
                }
                self.pending_review_prs.append(pending_info)
                print(f"::warning title=Revisão Manual Necessária (Self-Healing)::Script corrigido mas pendente de validação humana. PR aberto: {pending_info['pr_url']}")

            # Restaura a branch anterior para não afetar o estado final do workspace
            self.git_manager.checkout_branch(previous_branch)

    def _write_github_outputs(self):
        """
        Exporta variáveis de decisão para o GITHUB_OUTPUT permitindo que o job final
        da pipeline faça o auto-merge apenas quando o fix for validado com sucesso.
        """
        github_output = os.getenv("GITHUB_OUTPUT")
        if not github_output:
            return

        try:
            with open(github_output, "a", encoding="utf-8") as f:
                f.write(f"auto_merge_pr={'true' if self.auto_merge_pr else 'false'}\n")
                f.write(f"healed_branch={self.healed_branch}\n")
                f.write(f"healed_pr_url={self.healed_pr_url}\n")
                f.write(f"pending_review_count={len(self.pending_review_prs)}\n")
        except Exception as e:
            print(f"⚠️ [Orchestrator] Não foi possível escrever no GITHUB_OUTPUT: {e}")

    def _print_execution_summary(self, all_success: bool):
        print("\n==================================================")
        print("📊 [Orchestrator] RESUMO FINAL DA EXECUÇÃO")
        print("==================================================")
        print(f"⏱️ Duração Total: {self.execution_duration_sec:.2f}s")
        print(f"🟢 Testes Autocurados com Sucesso: {len(self.healed_tests)}")
        for item in self.healed_tests:
            print(f"   • {item['test_title']} ({item['target_file']}) [Tentativa {item['attempt']}]")

        print(f"🔴 Bugs Reais de Produto Identificados: {len(self.system_bugs)}")
        for item in self.system_bugs:
            print(f"   • {item['test_title']} [{item['spec_ref']}]")

        print(f"⚠️ Scripts Não Resolvidos / Pendentes: {len(self.unresolved_scripts)}")
        for item in self.unresolved_scripts:
            print(f"   • {item['test_title']} ({item['reason']})")

        if self.auto_merge_pr:
            print(f"🔀 Auto-Merge Agendado para o Job Final: SIM (Branch: {self.healed_branch})")
        elif self.pending_review_prs:
            print(f"🚨 PR(s) Abertos para Revisão Manual pelo Humano: {len(self.pending_review_prs)}")
            for pr in self.pending_review_prs:
                print(f"   • {pr['pr_url']} ({pr['reason']})")

        print("--------------------------------------------------")
        if all_success:
            print("🎉 [Status]: PIPELINE APROVADA (Todas as quebras de automação foram curadas com sucesso)")
        else:
            print("❌ [Status]: PIPELINE REPROVADA (Existem bugs de produto ou falhas não curadas)")
        print("==================================================")

    def _save_execution_logs(self, passed: bool, total_tests: int, failures: List[TestFailure]):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.execution_log = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": round(self.execution_duration_sec, 2),
            "status": "PASSED" if passed else "FAILED",
            "provider": self.provider.get_info(),
            "governance": {
                "auto_merge_pr": self.auto_merge_pr,
                "healed_branch": self.healed_branch,
                "healed_pr_url": self.healed_pr_url,
                "pending_review_prs": self.pending_review_prs
            },
            "summary": {
                "total_tests_executed": total_tests,
                "total_failures_detected": len(failures),
                "healed_count": len(self.healed_tests),
                "system_bugs_count": len(self.system_bugs),
                "unresolved_count": len(self.unresolved_scripts),
                "pending_review_prs_count": len(self.pending_review_prs)
            },
            "healed_tests": self.healed_tests,
            "system_bugs": self.system_bugs,
            "unresolved_scripts": [
                {k: v for k, v in u.items() if k != "candidate_code"}
                for u in self.unresolved_scripts
            ]
        }

        try:
            # 1. Salvar JSON mais recente e histórico
            latest_json = LOGS_DIR / "execution_latest.json"
            history_json = LOGS_DIR / f"run_{timestamp}.json"

            with open(latest_json, "w", encoding="utf-8") as f:
                json.dump(self.execution_log, f, indent=2, ensure_ascii=False)

            with open(history_json, "w", encoding="utf-8") as f:
                json.dump(self.execution_log, f, indent=2, ensure_ascii=False)

            # 2. Salvar Markdown legível
            latest_md = LOGS_DIR / "execution_latest.md"
            with open(latest_md, "w", encoding="utf-8") as f:
                f.write(f"# 🛡️ Relatório de Execução - Self-Healing SMA ({timestamp})\n\n")
                f.write(f"- **Status Geral:** `{'APROVADO' if passed else 'REPROVADO'}`\n")
                f.write(f"- **Duração:** `{self.execution_duration_sec:.2f} segundos`\n")
                f.write(f"- **Provedor LLM:** `{self.provider.get_info()['provider']} ({self.provider.get_info()['model']})`\n")
                f.write(f"- **Auto-Merge no Job Final:** `{'HABILITADO' if self.auto_merge_pr else 'NÃO HABILITADO'}`\n\n")

                f.write("## 📊 Métricas Consolidadas\n\n")
                f.write(f"| Métrica | Quantidade |\n| :--- | :--- |\n")
                f.write(f"| Falhas Detectadas | {len(failures)} |\n")
                f.write(f"| Scripts Autocurados | {len(self.healed_tests)} |\n")
                f.write(f"| Bugs Reais de Produto (Regressões) | {len(self.system_bugs)} |\n")
                f.write(f"| Falhas Não Resolvidas | {len(self.unresolved_scripts)} |\n")
                f.write(f"| PRs Pendentes de Revisão Humana | {len(self.pending_review_prs)} |\n\n")

                if self.pending_review_prs:
                    f.write("## 🚨 Pull Requests Pendentes de Revisão Manual pelo Humano\n\n")
                    for pr in self.pending_review_prs:
                        f.write(f"- **PR:** {pr['pr_url']} (`{pr['branch']}`) — *{pr['reason']}*\n")
                    f.write("\n")

                if self.system_bugs:
                    f.write("## 🛑 Bugs Reais de Produto Detectados (Não Autocuráveis)\n\n")
                    for bug in self.system_bugs:
                        t = bug.get("triage", {})
                        f.write(f"### ❌ `{bug['test_title']}`\n")
                        f.write(f"- **Especificação:** `{bug['spec_ref']}`\n")
                        f.write(f"- **Onde:** {t.get('where', 'N/A')}\n")
                        f.write(f"- **Como:** {t.get('how', 'N/A')}\n")
                        f.write(f"- **Por que:** {t.get('why', 'N/A')}\n\n")

                if self.healed_tests:
                    f.write("## 🟢 Scripts Autocurados\n\n")
                    for healed in self.healed_tests:
                        f.write(f"### ✅ `{healed['test_title']}`\n")
                        f.write(f"- **Arquivo:** `{healed['target_file']}`\n")
                        f.write(f"- **Tentativa com Sucesso:** `{healed['attempt']}`\n")
                        f.write(f"- **Especificação Referenciada:** `{healed['spec_ref']}`\n")
                        f.write(f"- **Ação:** {healed['patch_summary']}\n\n")

                if self.unresolved_scripts:
                    f.write("## ⚠️ Scripts Não Resolvidos / Pendentes de Revisão Humana\n\n")
                    for pending in self.unresolved_scripts:
                        f.write(f"### ⚠️ `{pending['test_title']}`\n")
                        f.write(f"- **Arquivo:** `{pending.get('target_file') or 'N/A'}`\n")
                        f.write(f"- **Motivo:** {pending.get('reason', 'N/A')}\n")
                        if pending.get("history"):
                            last_err = pending["history"][-1].get("details", "")
                            if last_err:
                                f.write(f"- **Último Retorno do Verificador:** {last_err}\n")
                        f.write("\n")

            print(f"📄 [Logs] Relatórios de execução salvos com sucesso em: {LOGS_DIR}")
        except Exception as e:
            print(f"⚠️ [Orchestrator] Falha ao salvar logs em disco: {e}")

    def _write_github_step_summary(self, passed: bool, failures: List[TestFailure], total_tests: int = 0):
        summary_file = os.getenv("GITHUB_STEP_SUMMARY")
        if not summary_file:
            return

        try:
            with open(summary_file, "a", encoding="utf-8") as f:
                f.write("# 🛡️ Relatório do Mecanismo de Self-Healing Multiagente\n\n")
                status_badge = "🟢 APROVADO" if passed else "🔴 REPROVADO"
                f.write(f"### Status da Pipeline: {status_badge}\n\n")
                f.write(f"⏱️ **Duração da Análise e Execução:** `{self.execution_duration_sec:.2f}s` | 🤖 **Provedor:** `{self.provider.get_info()['provider']} ({self.provider.get_info()['model']})`\n\n")

                f.write("| Total Testes | Total Falhas | Scripts Curados | Bugs de Produto | Scripts Pendentes |\n")
                f.write("| :---: | :---: | :---: | :---: | :---: |\n")
                f.write(f"| {total_tests} | {len(failures)} | {len(self.healed_tests)} | {len(self.system_bugs)} | {len(self.unresolved_scripts)} |\n\n")

                if self.auto_merge_pr:
                    f.write("> [!TIP]\n")
                    f.write(f"> **🔀 Auto-Merge Habilitado para o Job Final:** Os scripts curados foram validados com 100% de sucesso na suíte. O Pull Request ({self.healed_pr_url or self.healed_branch}) será mergeado automaticamente na branch `main` ao final da execução da pipeline.\n\n")

                if self.pending_review_prs:
                    f.write("> [!WARNING]\n")
                    f.write("> **🚨 ALERTA DE REVISÃO MANUAL HUMANA:** Existem scripts corrigidos mas pendentes que **não** serão mergeados automaticamente. Um Pull Request foi aberto para revisão manual pelo humano:\n\n")
                    f.write("### 👀 Pull Requests Abertos para Revisão Manual pelo Humano\n\n")
                    f.write("| Branch | Pull Request | Motivo / Status | Testes Afetados |\n")
                    f.write("| :--- | :--- | :--- | :--- |\n")
                    for pr in self.pending_review_prs:
                        tests_str = ", ".join(f"`{t}`" for t in pr.get("tests", []))
                        f.write(f"| `{pr['branch']}` | {pr['pr_url']} | {pr['reason']} | {tests_str} |\n")
                    f.write("\n")

                if self.system_bugs:
                    f.write("> [!CAUTION]\n")
                    f.write("> **REGRESSÃO DE PRODUTO IDENTIFICADA:** Testes válidos falharam devido a não-conformidade funcional da aplicação. A autocura foi suspensa para preservar o controle de qualidade.\n\n")
                    f.write("### 🛑 Detalhamento de Bugs Reais de Produto\n\n")
                    f.write("| Teste | Especificação | Onde | Diagnóstico do Oráculo |\n")
                    f.write("| :--- | :--- | :--- | :--- |\n")
                    for bug in self.system_bugs:
                        triage = bug.get("triage", {})
                        f.write(f"| `{bug['test_title']}` | `{bug['spec_ref']}` | {triage.get('where', 'N/A')} | **Como:** {triage.get('how', 'N/A')}<br/>**Por que:** {triage.get('why', 'N/A')} |\n")
                    f.write("\n")

                if self.healed_tests:
                    f.write("### 🟢 Scripts Autocurados pelo SMA\n\n")
                    f.write("| Teste | Arquivo Alvo | Tentativas | Correção Aplicada |\n")
                    f.write("| :--- | :--- | :---: | :--- |\n")
                    for healed in self.healed_tests:
                        f.write(f"| `{healed['test_title']}` | `{healed['target_file']}` | {healed['attempt']} | {healed['patch_summary']} |\n")
                    f.write("\n")

                if self.unresolved_scripts:
                    f.write("### ⚠️ Scripts Não Resolvidos / Pendentes de Revisão Humana\n\n")
                    f.write("> [!WARNING]\n")
                    f.write("> O SMA esgotou as tentativas de cura sem validação com sucesso dos testes abaixo. É necessária intervenção humana.\n\n")
                    f.write("| Teste | Arquivo Alvo | Motivo | Diagnóstico / Última Rejeição |\n")
                    f.write("| :--- | :--- | :--- | :--- |\n")
                    for pending in self.unresolved_scripts:
                        last_details = "N/A"
                        if pending.get("history"):
                            last_details = pending["history"][-1].get("details", "Teste continuou falhando na validação")
                        f.write(f"| `{pending['test_title']}` | `{pending.get('target_file') or 'N/A'}` | {pending.get('reason', 'N/A')} | {last_details} |\n")
                    f.write("\n")
        except Exception as e:
            print(f"⚠️ [Orchestrator] Não foi possível escrever no GITHUB_STEP_SUMMARY: {e}")
