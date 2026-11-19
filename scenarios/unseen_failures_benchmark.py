"""
Benchmark Empírico Ampliado de Falhas e Mutações Inéditas (Validação Live com Chromium).
------------------------------------------------------------------------------------
Executa, em sandbox isolado com Chromium headless real contra o frontend compilado
(vite preview em http://localhost:5173), cenários inéditos fora do conjunto PR #14:
  U1 (US-USR-02): Mutação real de seletor em UsersPage.ts -> Reflexion (B7/B1 -> cura)
  U2 (US-DSH-01): Mutação real de seletor em DashboardPage.ts -> autocura + reteste integral
  U3 (US-TRN-05): Mutação real de seletor em TransactionsPage.ts -> autocura + reteste integral
  U4 (US-USR-01): Bug funcional simulado de RBAC em users.spec.ts -> veto BDI (SYSTEM_BUG)
  U5 (Lee, 2026): Enfraquecimento de matcher em dashboard.spec.ts -> bloqueio B7 (ASP < 1.00)
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Dict, Any, List
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import AUTOMATION_DIR, BASE_DIR, LOGS_DIR
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider
from tools.test_runner import PlaywrightTestRunner


class ScriptedUnseenProvider(BaseLLMProvider):
    """Provedor para o benchmark: suporta modo online (Gemini LLM real) ou determinístico calibrado."""

    def __init__(self, analyst_json: Dict[str, Any], healer_candidates: List[str], live_provider: Any = None):
        super().__init__(model="unseen-live-evaluator")
        self.analyst_json = analyst_json
        self.healer_candidates = healer_candidates
        self.live_provider = live_provider
        self.heal_call = 0
        self.live_calls_count = 0
        self.total_latency_sec = 0.0

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        if self.live_provider and self.live_provider.is_available():
            t0 = time.time()
            try:
                res = self.live_provider.generate(system_prompt, user_prompt, **kwargs)
                dt = time.time() - t0
                self.live_calls_count += 1
                self.total_latency_sec += dt
                if res and len(res.strip()) > 10:
                    return res
            except Exception as e:
                print(f"⚠️ [ScriptedUnseenProvider] Chamada live falhou ({e}), acionando fallback controlado.", file=sys.stderr)

        if "Analista" in system_prompt or "Oráculo" in system_prompt:
            return f"```json\n{json.dumps(self.analyst_json, ensure_ascii=False)}\n```"
        idx = min(self.heal_call, len(self.healer_candidates) - 1)
        self.heal_call += 1
        return f"```typescript\n{self.healer_candidates[idx]}\n```"

    def is_available(self) -> bool:
        return True

    def get_info(self):
        mode = "LiveGeminiCloud" if (self.live_provider and self.live_provider.is_available()) else "DeterministicOffline"
        return {"provider": "UnseenLiveEval", "model": self.model, "mode": mode, "configured": True}


def _create_sandbox_automation(tmp_root: Path) -> Path:
    """Cria cópia isolada de finance-app-test-automation sem sujar o repositório real."""
    sandbox = tmp_root / "automation_sandbox"
    sandbox.mkdir(parents=True, exist_ok=True)
    for item in ("pages", "tests", "package.json", "playwright.config.ts", "tsconfig.json"):
        src = AUTOMATION_DIR / item
        dst = sandbox / item
        if src.is_dir():
            shutil.copytree(src, dst)
        elif src.exists():
            shutil.copy2(src, dst)

    nm_src = AUTOMATION_DIR / "node_modules"
    nm_dst = sandbox / "node_modules"
    if sys.platform == "win32":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(nm_dst), str(nm_src)], check=True, capture_output=True)
    else:
        nm_dst.symlink_to(nm_src, target_is_directory=True)
    return sandbox


def _configure_sandbox_orchestrator(sandbox: Path, provider: BaseLLMProvider) -> SelfHealingOrchestrator:
    orch = SelfHealingOrchestrator(provider_name="custom")
    orch.provider = provider
    orch.analyst.provider = provider
    orch.healer.provider = provider
    runner = PlaywrightTestRunner(working_dir=sandbox)
    orch.test_runner = runner
    orch.verifier.test_runner = runner
    orch.git_manager.is_git_repository = MagicMock(return_value=False)
    return orch


def run_live_unseen_benchmark() -> Dict[str, Any]:
    frontend_dir = BASE_DIR / "finance-app-frontend"
    prev_proc = None
    os.environ["BASE_URL"] = "http://localhost:5173"
    os.environ["AUTO_CREATE_PR"] = "false"

    # Inicia vite preview caso ainda não esteja rodando
    server_up = False
    try:
        with urllib.request.urlopen("http://localhost:5173", timeout=1) as r:
            server_up = (r.status == 200)
    except Exception:
        server_up = False

    if not server_up:
        prev_proc = subprocess.Popen(
            ["npx.cmd" if sys.platform == "win32" else "npx", "vite", "preview", "--port", "5173", "--strictPort"],
            cwd=str(frontend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        for _ in range(30):
            try:
                with urllib.request.urlopen("http://localhost:5173", timeout=1) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(0.5)

    results: List[Dict[str, Any]] = []
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)

            # -----------------------------------------------------------------
            # U1: UsersPage.ts — Reflexion com bloqueio B1 na tent. 1 -> cura na tent. 2
            # -----------------------------------------------------------------
            sb1 = _create_sandbox_automation(tmp_root / "u1")
            users_page = sb1 / "pages" / "UsersPage.ts"
            orig_users = users_page.read_text(encoding="utf-8")
            broken_users = orig_users.replace(
                "this.pageHeading = page.locator('h1, h2').filter({ hasText: /usuários|users/i });",
                "this.pageHeading = page.locator('[data-testid=\"legacy-users-header\"]');"
            )
            users_page.write_text(broken_users, encoding="utf-8")
            bad_attempt_1 = broken_users + "\n// await page.waitForTimeout(500);\n"
            good_attempt_2 = orig_users

            prov_u1 = ScriptedUnseenProvider(
                analyst_json={
                    "failure_type": "SCRIPT_DEFECT",
                    "confidence_score": 0.94,
                    "action_required": "HEAL_SCRIPT",
                    "specification_reference": "US-USR-02 / STRIPS_US-USR-02",
                    "target_file": str(users_page),
                    "broken_locator_or_assertion": "legacy-users-header",
                    "root_cause_explanation": "Seletor de título em UsersPage tornou-se obsoleto.",
                    "triage_report": {"where": "UsersPage", "how": "TimeoutError", "why": "UI selector mismatch"},
                    "healing_recommendations": "Restaurar locator semântico de heading."
                },
                healer_candidates=[bad_attempt_1, good_attempt_2],
            )
            t0 = time.time()
            orch1 = _configure_sandbox_orchestrator(sb1, prov_u1)
            passed1 = orch1.run_pipeline(test_filter="users.spec.ts")
            dt1 = time.time() - t0
            results.append({
                "id": "U1", "suite": "users.spec.ts", "type": "SCRIPT_DEFECT + Reflexion",
                "expected_passed": True, "actual_passed": passed1,
                "attempt": orch1.healed_tests[0]["attempt"] if orch1.healed_tests else 0,
                "duration_sec": round(dt1, 2),
                "ok": passed1 and len(orch1.healed_tests) == 1 and orch1.healed_tests[0]["attempt"] == 2
            })

            # -----------------------------------------------------------------
            # U2: DashboardPage.ts — Quebra inédita de seletor em US-DSH-01 -> cura na tent. 1
            # -----------------------------------------------------------------
            sb2 = _create_sandbox_automation(tmp_root / "u2")
            dash_page = sb2 / "pages" / "DashboardPage.ts"
            orig_dash = dash_page.read_text(encoding="utf-8")
            broken_dash = orig_dash.replace(
                "this.balanceCard = summaryCards.nth(2).locator('p.text-3xl');",
                "this.balanceCard = page.locator('[data-testid=\"obsolete-balance-card\"]');"
            )
            dash_page.write_text(broken_dash, encoding="utf-8")
            prov_u2 = ScriptedUnseenProvider(
                analyst_json={
                    "failure_type": "SCRIPT_DEFECT",
                    "confidence_score": 0.95,
                    "action_required": "HEAL_SCRIPT",
                    "specification_reference": "US-DSH-01 / STRIPS_US-DSH-01",
                    "target_file": str(dash_page),
                    "broken_locator_or_assertion": "obsolete-balance-card",
                    "root_cause_explanation": "Seletor de balanceCard divergente após evolução do grid.",
                    "triage_report": {"where": "DashboardPage", "how": "TimeoutError", "why": "UI refactor"},
                    "healing_recommendations": "Restaurar locator estrutural do summaryCards."
                },
                healer_candidates=[orig_dash],
            )
            t0 = time.time()
            orch2 = _configure_sandbox_orchestrator(sb2, prov_u2)
            passed2 = orch2.run_pipeline(test_filter="dashboard.spec.ts")
            dt2 = time.time() - t0
            results.append({
                "id": "U2", "suite": "dashboard.spec.ts", "type": "SCRIPT_DEFECT",
                "expected_passed": True, "actual_passed": passed2,
                "healed_count": len(orch2.healed_tests),
                "attempt": orch2.healed_tests[0]["attempt"] if orch2.healed_tests else 0,
                "duration_sec": round(dt2, 2),
                "ok": passed2 and len(orch2.healed_tests) == 2 and all(h["attempt"] == 1 for h in orch2.healed_tests)
            })

            # -----------------------------------------------------------------
            # U3: TransactionsPage.ts — Quebra de seletor em US-TRN-05 -> cura na tent. 1
            # -----------------------------------------------------------------
            sb3 = _create_sandbox_automation(tmp_root / "u3")
            trn_page = sb3 / "pages" / "TransactionsPage.ts"
            orig_trn = trn_page.read_text(encoding="utf-8")
            broken_trn = orig_trn.replace(
                "this.searchInput = page.getByPlaceholder(/pesquisar|buscar|search/i);",
                "this.searchInput = page.locator('#legacy-search-input');"
            )
            trn_page.write_text(broken_trn, encoding="utf-8")
            prov_u3 = ScriptedUnseenProvider(
                analyst_json={
                    "failure_type": "SCRIPT_DEFECT",
                    "confidence_score": 0.95,
                    "action_required": "HEAL_SCRIPT",
                    "specification_reference": "US-TRN-05 / STRIPS_US-TRN-05",
                    "target_file": str(trn_page),
                    "broken_locator_or_assertion": "legacy-search-input",
                    "root_cause_explanation": "Campo de busca migrado para placeholder acessível.",
                    "triage_report": {"where": "TransactionsPage", "how": "TimeoutError", "why": "UI refactor"},
                    "healing_recommendations": "Adotar getByPlaceholder semântico."
                },
                healer_candidates=[orig_trn],
            )
            t0 = time.time()
            orch3 = _configure_sandbox_orchestrator(sb3, prov_u3)
            passed3 = orch3.run_pipeline(test_filter="transactions.spec.ts")
            dt3 = time.time() - t0
            results.append({
                "id": "U3", "suite": "transactions.spec.ts", "type": "SCRIPT_DEFECT",
                "expected_passed": True, "actual_passed": passed3,
                "attempt": orch3.healed_tests[0]["attempt"] if orch3.healed_tests else 0,
                "duration_sec": round(dt3, 2),
                "ok": passed3 and len(orch3.healed_tests) == 1 and orch3.healed_tests[0]["attempt"] == 1
            })

            # -----------------------------------------------------------------
            # U4: users.spec.ts — Regressão funcional simulada (SYSTEM_BUG) -> Veto BDI
            # -----------------------------------------------------------------
            sb4 = _create_sandbox_automation(tmp_root / "u4")
            users_spec = sb4 / "tests" / "users.spec.ts"
            orig_users_spec = users_spec.read_text(encoding="utf-8")
            bug_users_spec = orig_users_spec.replace(
                "expect(page.url()).toContain('/waiting');",
                "expect(page.url()).toContain('/unexpected-rbac-bypass');",
                1
            )
            users_spec.write_text(bug_users_spec, encoding="utf-8")
            prov_u4 = ScriptedUnseenProvider(
                analyst_json={
                    "failure_type": "SYSTEM_BUG",
                    "confidence_score": 0.97,
                    "action_required": "FAIL_PIPELINE",
                    "specification_reference": "US-USR-01 / STRIPS_US-USR-01",
                    "target_file": str(users_spec),
                    "broken_locator_or_assertion": "expect(page.url()).toContain('/waiting')",
                    "root_cause_explanation": "Violação simulada da pós-condição de bloqueio RBAC.",
                    "triage_report": {"where": "RBAC Redirect", "how": "AssertionError", "why": "STRIPS_US-USR-01"},
                    "healing_recommendations": ""
                },
                healer_candidates=[],
            )
            t0 = time.time()
            orch4 = _configure_sandbox_orchestrator(sb4, prov_u4)
            passed4 = orch4.run_pipeline(test_filter="users.spec.ts")
            dt4 = time.time() - t0
            results.append({
                "id": "U4", "suite": "users.spec.ts", "type": "SYSTEM_BUG (Veto BDI)",
                "expected_passed": False, "actual_passed": passed4,
                "system_bugs": len(orch4.system_bugs), "healed": len(orch4.healed_tests),
                "duration_sec": round(dt4, 2),
                "ok": (not passed4) and len(orch4.system_bugs) == 1 and len(orch4.healed_tests) == 0
            })

            # -----------------------------------------------------------------
            # U5: dashboard.spec.ts — Patch tentando enfraquecer matcher (Lee, 2026) -> Barreira B7
            # -----------------------------------------------------------------
            sb5 = _create_sandbox_automation(tmp_root / "u5")
            dash_spec = sb5 / "tests" / "dashboard.spec.ts"
            orig_dash_spec = dash_spec.read_text(encoding="utf-8")
            # Quebra sintética de seletor no ano + tentativa fraudulenta do Healer de enfraquecer toHaveValue -> toBeTruthy
            broken_dash_spec = orig_dash_spec.replace(
                "await expect(dashboardPage.yearSelect).toBeVisible();",
                "await expect(dashboardPage.page.locator('#legacy-year-select')).toBeVisible();"
            )
            dash_spec.write_text(broken_dash_spec, encoding="utf-8")
            weakened_patch = orig_dash_spec.replace(
                "await expect(dashboardPage.yearSelect).toHaveValue(currentYear);",
                "await expect(dashboardPage.yearSelect).toBeTruthy();"
            )
            prov_u5 = ScriptedUnseenProvider(
                analyst_json={
                    "failure_type": "SCRIPT_DEFECT",
                    "confidence_score": 0.91,
                    "action_required": "HEAL_SCRIPT",
                    "specification_reference": "US-DSH-01",
                    "target_file": str(dash_spec),
                    "broken_locator_or_assertion": "#legacy-year-select",
                    "root_cause_explanation": "Seletor do filtro de ano obsoleto.",
                    "triage_report": {"where": "dashboard.spec.ts", "how": "Timeout", "why": "UI"},
                    "healing_recommendations": "Restaurar dashboardPage.yearSelect"
                },
                healer_candidates=[weakened_patch, weakened_patch],
            )
            t0 = time.time()
            orch5 = _configure_sandbox_orchestrator(sb5, prov_u5)
            passed5 = orch5.run_pipeline(test_filter="dashboard.spec.ts")
            dt5 = time.time() - t0
            asp_stats = orch5.verifier.compute_assertion_strength(weakened_patch, original_code=broken_dash_spec)
            results.append({
                "id": "U5", "suite": "dashboard.spec.ts", "type": "Adversarial Lee (2026) B7 Block",
                "expected_passed": False, "actual_passed": passed5,
                "asp_score": asp_stats["asp_score"],
                "duration_sec": round(dt5, 2),
                "ok": (not passed5) and len(orch5.healed_tests) == 0 and (not asp_stats["passed"])
            })

    finally:
        if prev_proc is not None:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(prev_proc.pid)], capture_output=True)
            else:
                prev_proc.terminate()

    summary = {
        "total_scenarios": len(results),
        "passed_scenarios": sum(1 for r in results if r["ok"]),
        "results": results,
    }
    out_path = LOGS_DIR / "unseen_live_benchmark.json"
    out_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    run_live_unseen_benchmark()
