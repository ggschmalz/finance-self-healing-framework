import os
import json
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import TestFailure, TestRunResult
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider
from config import LOGS_DIR


class MockProvider(BaseLLMProvider):
    def __init__(self):
        super().__init__(model="mock-model")

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        return "{}"

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "mock", "model": "mock-model", "configured": True}


class TestOrchestratorLifecycle(unittest.TestCase):

    def setUp(self):
        self.orchestrator = SelfHealingOrchestrator(provider_name="custom")
        self.mock_provider = MockProvider()
        self.orchestrator.provider = self.mock_provider
        self.orchestrator.analyst.provider = self.mock_provider
        self.orchestrator.healer.provider = self.mock_provider
        self.orchestrator.verifier.provider = self.mock_provider

    def test_feedback_loop_retry_mechanism(self):
        """
        Valida que o orquestrador injeta o feedback da tentativa 1 no HealerAgent
        quando a verificação falha na primeira tentativa e passa na segunda.
        """
        failure = TestFailure(
            title="deve cadastrar transacao",
            file_path="tests/transactions.spec.ts",
            error_message="TimeoutError: locator.click"
        )

        # Mock Analyst
        analysis_mock = {
            "status": "success",
            "failure_type": "SCRIPT_DEFECT",
            "action_required": "HEAL_SCRIPT",
            "confidence_score": 0.90,
            "target_file": "pages/TransactionsPage.ts",
            "specification_reference": "US-TRN-01",
            "healing_recommendations": "Atualizar botão de confirmação"
        }

        # Mock Healer: grava os contextos recebidos em cada tentativa
        received_contexts = []
        def mock_healer_run(ctx):
            received_contexts.append(ctx)
            return {"status": "success", "patched_code": "code"}

        self.orchestrator.healer.run = mock_healer_run

        # Mock Verifier: falha na tentativa 1, passa na tentativa 2
        verifier_responses = [
            {"verified": False, "message": "Guardrail violado: waitForTimeout detectado"},
            {"verified": True, "message": "Teste passou com sucesso"}
        ]
        self.orchestrator.verifier.run = MagicMock(side_effect=verifier_responses)
        self.orchestrator.git_manager.ensure_session_branch = MagicMock(return_value="branch-test")
        self.orchestrator.git_manager.create_healing_branch = MagicMock(return_value="branch-test")
        self.orchestrator.git_manager.commit_file = MagicMock(return_value=True)
        self.orchestrator.git_manager.commit_changes = MagicMock(return_value=True)
        self.orchestrator.git_manager.push_and_create_pr = MagicMock(return_value="https://github.com/pulls/1")

        success = self.orchestrator._execute_healing_loop(failure, analysis_mock)

        self.assertTrue(success, "O teste deveria ter sido curado na tentativa 2")
        self.assertEqual(len(received_contexts), 2, "Deveria ter executado 2 tentativas")
        self.assertNotIn("previous_attempt_error", received_contexts[0])
        self.assertIn("previous_attempt_error", received_contexts[1])
        self.assertEqual(received_contexts[1]["previous_attempt_error"], "Guardrail violado: waitForTimeout detectado")
        self.assertEqual(self.orchestrator.healed_tests[0]["attempt"], 2)

    def test_mixed_scenario_partial_healing_and_pipeline_block(self):
        """
        Valida o Cenário 3 do TCC (Misto):
        - Falha 1: SCRIPT_DEFECT (curada com sucesso)
        - Falha 2: SYSTEM_BUG (bloqueada pelo oráculo)
        Resultado esperado:
        - Pipeline retorna False (reprovada)
        - Falha 1 está na lista de healed_tests
        - Falha 2 está na lista de system_bugs
        """
        fail_script = TestFailure(title="Script Quebrado", file_path="tests/settings.spec.ts")
        fail_bug = TestFailure(title="Bug Real de Negocio", file_path="tests/auth.spec.ts")

        self.orchestrator.test_runner.run_tests = MagicMock(return_value=TestRunResult(
            passed=False,
            total_tests=2,
            failed_tests=2,
            failures=[fail_script, fail_bug]
        ))

        def mock_analyst_run(ctx):
            f = ctx["failure"]
            if f.title == "Script Quebrado":
                return {
                    "status": "success",
                    "failure_type": "SCRIPT_DEFECT",
                    "action_required": "HEAL_SCRIPT",
                    "confidence_score": 0.95,
                    "target_file": "pages/SettingsPage.ts",
                    "specification_reference": "US-CFG-01",
                    "triage_report": {"where": "Settings", "how": "DOM alterado", "why": "Radix UI"}
                }
            else:
                return {
                    "status": "success",
                    "failure_type": "SYSTEM_BUG",
                    "action_required": "FAIL_PIPELINE",
                    "confidence_score": 0.98,
                    "target_file": "pages/AuthPage.ts",
                    "specification_reference": "STRIPS_US-AUT-03",
                    "triage_report": {"where": "Logout", "how": "Redirect não ocorreu", "why": "Pós-condição STRIPS violada"}
                }

        self.orchestrator.analyst.run = mock_analyst_run
        self.orchestrator.healer.run = MagicMock(return_value={"status": "success"})
        self.orchestrator.verifier.run = MagicMock(return_value={"verified": True})
        self.orchestrator.git_manager.session_branch = "branch-1"
        self.orchestrator.git_manager.ensure_session_branch = MagicMock(return_value="branch-1")
        self.orchestrator.git_manager.create_healing_branch = MagicMock(return_value="branch-1")
        self.orchestrator.git_manager.commit_file = MagicMock(return_value=True)
        self.orchestrator.git_manager.commit_changes = MagicMock(return_value=True)
        self.orchestrator.git_manager.push_and_create_pr = MagicMock(return_value="https://github.com/pulls/2")

        pipeline_status = self.orchestrator.run_pipeline()

        self.assertFalse(pipeline_status, "A pipeline DEVE ser reprovada devido ao bug de sistema")
        self.assertEqual(len(self.orchestrator.healed_tests), 1, "O script de teste deveria ter sido curado")
        self.assertEqual(len(self.orchestrator.system_bugs), 1, "O bug de sistema deveria ter sido bloqueado")
        self.assertEqual(self.orchestrator.healed_tests[0]["test_title"], "Script Quebrado")
        self.assertEqual(self.orchestrator.system_bugs[0]["test_title"], "Bug Real de Negocio")

    def test_logs_persistence_on_disk(self):
        """
        Valida que os logs em disco (execution_latest.json e execution_latest.md)
        são criados e contêm as métricas da execução.
        """
        self.orchestrator.test_runner.run_tests = MagicMock(return_value=TestRunResult(
            passed=True,
            total_tests=5
        ))

        self.orchestrator.run_pipeline()

        latest_json = LOGS_DIR / "execution_latest.json"
        latest_md = LOGS_DIR / "execution_latest.md"

        self.assertTrue(latest_json.exists(), "execution_latest.json deveria existir")
        self.assertTrue(latest_md.exists(), "execution_latest.md deveria existir")

        with open(latest_json, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data["status"], "PASSED")
        self.assertIn("duration_seconds", data)
        self.assertIn("summary", data)


if __name__ == "__main__":
    unittest.main()
