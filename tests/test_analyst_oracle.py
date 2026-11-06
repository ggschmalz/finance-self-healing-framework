import unittest
from pathlib import Path
from unittest.mock import MagicMock

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import TestFailure
from agents.analyst_agent import AnalystAgent
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider


class MockProvider(BaseLLMProvider):
    def __init__(self, response_text: str = ""):
        super().__init__(model="mock-model")
        self.response_text = response_text

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        return self.response_text

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "mock", "model": "mock-model", "configured": True}


class TestAnalystOracle(unittest.TestCase):

    def setUp(self):
        self.mock_provider = MockProvider()
        self.analyst = AnalystAgent(provider=self.mock_provider)

    def test_load_ground_truth_for_all_specs(self):
        specs = [
            "auth.spec.ts",
            "transactions.spec.ts",
            "dashboard.spec.ts",
            "settings.spec.ts",
            "users.spec.ts",
            "credit_cards.spec.ts",
        ]
        for spec in specs:
            gt = self.analyst._get_ground_truth(f"tests/{spec}", f"Teste em {spec}")
            self.assertIsNotNone(gt["spec_key"], f"Spec {spec} não foi localizada na matriz.")
            self.assertIn("user_stories_content", gt)
            self.assertIn("strips_content", gt)
            self.assertTrue(len(gt["user_stories_content"]) > 50, f"US vazia para {spec}")
            self.assertTrue(len(gt["strips_content"]) > 50, f"STRIPS vazio para {spec}")

    def test_oracle_classifies_script_defect(self):
        self.mock_provider.response_text = """
        ```json
        {
          "failure_type": "SCRIPT_DEFECT",
          "confidence_score": 0.96,
          "action_required": "HEAL_SCRIPT",
          "specification_reference": "US-CFG-01 / STRIPS_US-CFG-01",
          "target_file": "pages/SettingsPage.ts",
          "broken_locator_or_assertion": "page.locator('#btn-theme-dark')",
          "root_cause_explanation": "O seletor #btn-theme-dark mudou no DOM para um switch acessivel.",
          "triage_report": {
            "where": "Tela de Configuracoes",
            "how": "TimeoutError ao procurar elemento #btn-theme-dark",
            "why": "A US-CFG-01 prevê alternancia de tema. A funcionalidade existe com novo seletor."
          },
          "healing_recommendations": "Usar page.getByRole('switch', { name: /tema/i })"
        }
        ```
        """
        failure = TestFailure(
            title="deve alternar para modo escuro",
            file_path="tests/settings.spec.ts",
            error_message="TimeoutError: locator.click: Timeout 10000ms exceeded looking for #btn-theme-dark",
            stack_trace="pages/SettingsPage.ts:18:12"
        )

        result = self.analyst.run({"failure": failure})
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["failure_type"], "SCRIPT_DEFECT")
        self.assertEqual(result["action_required"], "HEAL_SCRIPT")
        self.assertGreaterEqual(result["confidence_score"], 0.70)
        self.assertIn("switch", result["healing_recommendations"])

    def test_oracle_classifies_system_bug(self):
        self.mock_provider.response_text = """
        {
          "failure_type": "SYSTEM_BUG",
          "confidence_score": 0.98,
          "action_required": "FAIL_PIPELINE",
          "specification_reference": "STRIPS_US-AUT-03",
          "target_file": "pages/AuthPage.ts",
          "broken_locator_or_assertion": "expect(page).toHaveURL(/login/)",
          "root_cause_explanation": "O botao Sair foi clicado mas o router nao redirecionou para /login.",
          "triage_report": {
            "where": "Menu de Usuario - Logout",
            "how": "Asserção toHaveURL falhou por timeout.",
            "why": "Violacao da regra de pos-condicao STRIPS_US-AUT-03: estado nao transicionou para login."
          },
          "healing_recommendations": ""
        }
        """
        failure = TestFailure(
            title="deve deslogar usuario com sucesso",
            file_path="tests/auth.spec.ts",
            error_message="Error: expect(page).toHaveURL(/login/) failed. Received: /dashboard",
            stack_trace="tests/auth.spec.ts:42:5"
        )

        result = self.analyst.run({"failure": failure})
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["failure_type"], "SYSTEM_BUG")
        self.assertEqual(result["action_required"], "FAIL_PIPELINE")

    def test_orchestrator_blocks_healing_on_system_bug(self):
        orchestrator = SelfHealingOrchestrator(provider_name="custom")
        orchestrator.provider = self.mock_provider
        orchestrator.analyst.provider = self.mock_provider

        # Configura mock para retornar SYSTEM_BUG
        self.mock_provider.response_text = """
        {
          "failure_type": "SYSTEM_BUG",
          "confidence_score": 0.95,
          "action_required": "FAIL_PIPELINE",
          "specification_reference": "STRIPS_US-TRN-01",
          "triage_report": {
            "where": "Formulario de Transacao",
            "how": "Valor zero foi aceito",
            "why": "Violacao de pre-condicao de transacao com valor valido"
          }
        }
        """
        failure = TestFailure(
            title="deve validar valor obrigatorio",
            file_path="tests/transactions.spec.ts",
            error_message="expect(toast).toBeVisible() failed"
        )

        success = orchestrator._process_failure(failure)
        self.assertFalse(success, "O orquestrador deveria retornar False para SYSTEM_BUG")
        self.assertEqual(len(orchestrator.system_bugs), 1)
        self.assertEqual(orchestrator.system_bugs[0]["spec_ref"], "STRIPS_US-TRN-01")


if __name__ == "__main__":
    unittest.main()
