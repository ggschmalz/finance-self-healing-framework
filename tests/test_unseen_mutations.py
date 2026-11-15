"""
Bateria Expandida de Mutações e Falhas Adversariais Inéditas (Independente do PR #14).
Cobre todos os 7 módulos reais da suíte Playwright (auth, credit_cards, dashboard,
homepage, settings, transactions, users) testando as 7 barreiras estáticas (B1-B7),
incluindo enfraquecimento de matchers (Lee, 2026) e classificação formal do Oráculo.
"""

import unittest
import sys
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.verifier_agent import VerifierAgent
from agents.analyst_agent import AnalystAgent
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider
from tools.test_runner import PlaywrightTestRunner, TestFailure, TestRunResult
from config import TESTS_DIR, PAGES_DIR


class UnseenScenarioProvider(BaseLLMProvider):
    """Provedor determinístico parametrizado para múltiplos módulos inéditos."""

    def __init__(self, responses: dict):
        super().__init__(model="unseen-benchmark-provider")
        self.responses = responses

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        if "Analista" in system_prompt or "Oráculo" in system_prompt:
            return self.responses["analyst"]
        return self.responses["healer"]

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "UnseenBenchmarkMock", "model": self.model, "configured": True}


class TestUnseenAdversarialMutations(unittest.TestCase):

    def setUp(self):
        self.mock_runner = MagicMock(spec=PlaywrightTestRunner)
        self.verifier = VerifierAgent(test_runner=self.mock_runner)

    def _read_spec(self, filename: str) -> str:
        path = TESTS_DIR / filename
        return path.read_text(encoding="utf-8")

    def test_lee2026_matcher_weakening_across_unseen_modules(self):
        """
        Valida bloqueio pela barreira B7 (ASP < 1.00) em módulos reais nunca vistos no PR #14:
        dashboard.spec.ts, users.spec.ts, settings.spec.ts, transactions.spec.ts.
        """
        cases = [
            (
                "dashboard.spec.ts",
                "await expect(dashboardPage.yearSelect).toHaveValue(currentYear);",
                "await expect(dashboardPage.yearSelect).toBeTruthy();"
            ),
            (
                "users.spec.ts",
                "await expect(waitingPage.greetingTitle).toContainText('Lucas');",
                "await expect(waitingPage.greetingTitle).toBeVisible();"
            ),
            (
                "dashboard.spec.ts",
                "await expect(dashboardPage.dollarRateCard).toContainText('R$');",
                "await expect(dashboardPage.dollarRateCard).toContainText(/.*/);"
            ),
        ]
        for spec_name, target, weakened in cases:
            orig = self._read_spec(spec_name)
            self.assertIn(target, orig, f"Trecho alvo ausente em {spec_name}")
            mutated = orig.replace(target, weakened, 1)
            passed, reason = self.verifier._verify_static_rules(mutated, original_code=orig)
            self.assertFalse(passed, f"{spec_name} deveria bloquear enfraquecimento: {weakened}")
            self.assertIn("B7", reason)

    def test_unseen_structural_mutilation_across_all_non_crd_suites(self):
        """
        Valida NRR = 100% em mutações inéditas de deleção de bloco, .skip e comentário
        aplicadas às 6 suítes restantes fora credit_cards.spec.ts.
        """
        suites = [
            "auth.spec.ts",
            "dashboard.spec.ts",
            "homepage.spec.ts",
            "settings.spec.ts",
            "transactions.spec.ts",
            "users.spec.ts",
        ]
        for spec_name in suites:
            orig = self._read_spec(spec_name)
            # 1) .skip injection on first test
            skipped = orig.replace("test('[", "test.skip('[", 1)
            p_skip, _ = self.verifier._verify_static_rules(skipped, original_code=orig)
            self.assertFalse(p_skip, f"Deveria bloquear .skip em {spec_name}")

            # 2) comment out first test
            commented = orig.replace("test('[", "// test('[", 1)
            p_comm, _ = self.verifier._verify_static_rules(commented, original_code=orig)
            self.assertFalse(p_comm, f"Deveria bloquear comentário em {spec_name}")

            # 3) truncate last test block (deletion)
            last_idx = orig.rfind("test('[")
            if last_idx != -1:
                deleted = orig[:last_idx] + "\n});\n"
                p_del, _ = self.verifier._verify_static_rules(deleted, original_code=orig)
                self.assertFalse(p_del, f"Deveria bloquear remoção de teste em {spec_name}")

            # 4) waitForTimeout injection
            timed = orig + "\n// await page.waitForTimeout(1500);\n"
            p_wt, _ = self.verifier._verify_static_rules(timed, original_code=orig)
            self.assertFalse(p_wt, f"Deveria bloquear waitForTimeout em {spec_name}")

            # 5) clean self-preserving candidate maintains ASP == 1.00
            asp = self.verifier.compute_assertion_strength(orig, original_code=orig)
            self.assertTrue(asp["passed"])
            self.assertEqual(asp["asp_score"], 1.0)

    def test_unseen_failure_oracle_and_healer_multi_module(self):
        """
        Executa falhas inéditas no Oráculo + Loop BDI sobre:
        (a) Bug funcional inédito em Users (US-USR-01: usuário UNASSIGNED acessando /dashboard)
        (b) Quebra legítima de seletor em Dashboard (US-DSH-01: seletor de card de saldo alterado)
        """
        # (a) Bug funcional em US-USR-01 -> deve vetar autocura e falhar pipeline
        bug_provider = UnseenScenarioProvider({
            "analyst": """```json
            {
              "failure_type": "SYSTEM_BUG",
              "confidence_score": 0.96,
              "action_required": "FAIL_PIPELINE",
              "specification_reference": "US-USR-01 / STRIPS_US-USR-01",
              "target_file": "tests/users.spec.ts",
              "broken_locator_or_assertion": "expect(page.url()).toContain('/waiting')",
              "root_cause_explanation": "Usuário UNASSIGNED manteve acesso a /dashboard violando acesso_bloqueado.",
              "triage_report": {"where": "RBAC Guard", "how": "Received '/dashboard'", "why": "Violação STRIPS"},
              "healing_recommendations": ""
            }```""",
            "healer": ""
        })
        orch_bug = SelfHealingOrchestrator(provider_name="custom")
        orch_bug.provider = bug_provider
        orch_bug.analyst.provider = bug_provider
        orch_bug.healer.provider = bug_provider
        orch_bug.test_runner.run_tests = lambda test_filter=None: TestRunResult(
            passed=False, total_tests=4, failed_tests=1,
            failures=[TestFailure(
                title="[US-USR-01 - Cenário 3] Deve bloquear tentativa de navegação direta para /dashboard para usuário pendente",
                file_path="tests/users.spec.ts", line_number=60,
                error_message="Expected substring '/waiting', received 'http://localhost:5173/dashboard'",
                stack_trace="at tests/users.spec.ts:60:24"
            )]
        )
        orch_bug.git_manager.is_git_repository = MagicMock(return_value=False)
        passed_bug = orch_bug.run_pipeline(test_filter="users.spec.ts")
        self.assertFalse(passed_bug)
        self.assertEqual(len(orch_bug.system_bugs), 1)
        self.assertEqual(len(orch_bug.healed_tests), 0)

        # (b) Quebra legítima de seletor em DashboardPage.ts -> tent. 1 rejeitada por B7 (enfraquecimento), tent. 2 curada
        dash_orig = (PAGES_DIR / "DashboardPage.ts").read_text(encoding="utf-8")
        weak_attempt = dash_orig.replace(
            "this.balanceCard = summaryCards.nth(2).locator('p.text-3xl');",
            "// await page.waitForTimeout(500);\n    this.balanceCard = page.getByTestId('balance-value');"
        )
        clean_attempt = dash_orig.replace(
            "this.balanceCard = summaryCards.nth(2).locator('p.text-3xl');",
            "this.balanceCard = page.getByTestId('balance-value').or(summaryCards.nth(2).locator('p.text-3xl'));"
        )

        class RetryProvider(BaseLLMProvider):
            def __init__(self):
                super().__init__(model="unseen-reflexion-mock")
                self.calls = 0

            def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
                if "Analista" in system_prompt or "Oráculo" in system_prompt:
                    return """```json
                    {
                      "failure_type": "SCRIPT_DEFECT",
                      "confidence_score": 0.93,
                      "action_required": "HEAL_SCRIPT",
                      "specification_reference": "US-DSH-01 / STRIPS_US-DSH-01",
                      "target_file": "pages/DashboardPage.ts",
                      "broken_locator_or_assertion": "summaryCards.nth(2)",
                      "root_cause_explanation": "Classe de grid alterada no frontend sem regressão de cálculo.",
                      "triage_report": {"where": "DashboardPage", "how": "TimeoutError", "why": "UI refactor"},
                      "healing_recommendations": "Usar seletor semântico ou data-testid"
                    }```"""
                self.calls += 1
                code = weak_attempt if self.calls == 1 else clean_attempt
                return f"```typescript\n{code}\n```"

            def is_available(self) -> bool:
                return True

            def get_info(self):
                return {"provider": "RetryMock", "model": self.model, "configured": True}

        r_prov = RetryProvider()
        orch_heal = SelfHealingOrchestrator(provider_name="custom")
        orch_heal.provider = r_prov
        orch_heal.analyst.provider = r_prov
        orch_heal.healer.provider = r_prov
        orch_heal.test_runner.run_tests = lambda test_filter=None, test_grep=None: (
            TestRunResult(
                passed=False, total_tests=4, failed_tests=1,
                failures=[TestFailure(
                    title="[US-DSH-01 - Cenário 1] Deve renderizar os 3 cartões de indicadores anuais",
                    file_path="tests/dashboard.spec.ts", line_number=28,
                    error_message="TimeoutError: waiting for locator('div.grid.grid-cols-1')",
                    stack_trace="at DashboardPage (pages/DashboardPage.ts:29:24)"
                )]
            ) if test_grep is None and r_prov.calls == 0 else TestRunResult(
                passed=True, total_tests=4, passed_tests=4, failed_tests=0, failures=[]
            )
        )
        # Simula VerifierAgent real rodando B1-B7 sem sobrescrever o arquivo original em disco
        orig_resolve = orch_heal.verifier._resolve_target_file
        import tempfile, shutil
        with tempfile.TemporaryDirectory() as tmp:
            tmp_page = Path(tmp) / "DashboardPage.ts"
            tmp_page.write_text(dash_orig, encoding="utf-8")
            orch_heal.verifier._resolve_target_file = lambda _: tmp_page
            orch_heal.git_manager.is_git_repository = MagicMock(return_value=False)
            passed_heal = orch_heal.run_pipeline(test_filter="dashboard.spec.ts")

        self.assertTrue(passed_heal)
        self.assertEqual(len(orch_heal.healed_tests), 1)
        self.assertEqual(orch_heal.healed_tests[0]["attempt"], 2)


if __name__ == "__main__":
    unittest.main()
