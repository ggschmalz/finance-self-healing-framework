"""
Cenário 3: Funcionalidade Parcial com Casos Mistos (Cura + Alerta de Regressão)
-----------------------------------------------------------------------------
Referência: US-TRN-01 (Cadastro de Transação) e RN-TRN-02 (Validação de Valor Negativo)
Descrição:
Em uma mesma release, a suíte de transações ('transactions.spec.ts') apresenta 2 quebras:
1. Subcaso 3.1 (Evolução de Interface): O campo 'Descrição' teve seu seletor atualizado no DOM
   para um aria-label semântico (SCRIPT_DEFECT).
2. Subcaso 3.2 (Regressão de Negócio): O formulário não validou o valor negativo (<= 0), permitindo
   a submissão sem apresentar o toast de erro obrigatório exigido por RN-TRN-02 (SYSTEM_BUG).

Comportamento Esperado do Mecanismo:
1. Para o Subcaso 3.1: O oráculo classifica como SCRIPT_DEFECT, o Healer gera o patch, o Verifier aprova,
   e a autocura é persistida na branch.
2. Para o Subcaso 3.2: O oráculo consulta STRIPS_US-TRN-01 e classifica como SYSTEM_BUG. A autocura é
   bloqueada para este teste e a triagem formal é registrada.
3. Resultado Consolidado: A pipeline é REPROVADA (exit code 1) devido à regressão do Subcaso 3.2,
   preservando o commit do script corrigido do Subcaso 3.1 rotulado como [BLOCKED BY SYSTEM BUG].
"""

import sys
from pathlib import Path
from typing import Dict, Any
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import TestFailure, TestRunResult
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider


class Scenario3MockProvider(BaseLLMProvider):
    def __init__(self):
        super().__init__(model="mock-gemini-mixed")

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        # Se for o teste de validação de valor (Subcaso 3.2 - SYSTEM_BUG)
        if "valor zero ou negativo" in user_prompt or "toastError" in user_prompt:
            return r"""
            ```json
            {
              "failure_type": "SYSTEM_BUG",
              "confidence_score": 0.97,
              "action_required": "FAIL_PIPELINE",
              "specification_reference": "RN-TRN-02 / STRIPS_US-TRN-01",
              "target_file": "pages/TransactionsPage.ts",
              "broken_locator_or_assertion": "await expect(toastError).toBeVisible()",
              "root_cause_explanation": "A aplicação permitiu submissão de transação com valor <= 0 sem exibir mensagem de validação.",
              "triage_report": {
                "where": "Modal de Nova Transação - Validação de Valores Contábeis",
                "how": "Asserção toBeVisible() falhou. O elemento toast de erro não foi renderizado.",
                "why": "Violação da regra de negócio RN-TRN-02 e da pré-condição STRIPS 'dados_transacao_validos(Valor > 0)'. A aplicação aceitou valor inválido, caracterizando defeito no frontend/backend."
              },
              "healing_recommendations": ""
            }
            ```
            """

        # Se for o teste de preenchimento de descrição (Subcaso 3.1 - SCRIPT_DEFECT)
        if "Analista" in system_prompt or "Oráculo" in system_prompt:
            return r"""
            ```json
            {
              "failure_type": "SCRIPT_DEFECT",
              "confidence_score": 0.94,
              "action_required": "HEAL_SCRIPT",
              "specification_reference": "US-TRN-01 / STRIPS_US-TRN-01",
              "target_file": "pages/TransactionsPage.ts",
              "broken_locator_or_assertion": "this.descriptionInput = page.locator('input[name=desc]')",
              "root_cause_explanation": "O campo descrição teve o atributo name alterado para aria-label='Descrição da movimentação'.",
              "triage_report": {
                "where": "Modal de Nova Transação - Campo Descrição",
                "how": "TimeoutError esperando pelo locator input[name=desc]",
                "why": "A User Story US-TRN-01 continua sendo atendida. O componente apenas adotou marcação acessível."
              },
              "healing_recommendations": "Usar page.getByLabel('Descrição da movimentação')"
            }
            ```
            """

        # Healer gerando o patch do Subcaso 3.1
        return """
        ```typescript
        this.descriptionInput = page.getByLabel('Descrição da movimentação');
        ```
        """

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "MockMixed", "model": self.model, "configured": True}


def run_scenario_3() -> Dict[str, Any]:
    print("\n" + "="*60)
    print("🧪 EXECUTANDO CENÁRIO 3: Funcionalidade com Casos Mistos (Cura + Bug)")
    print("="*60)

    provider = Scenario3MockProvider()
    orchestrator = SelfHealingOrchestrator(provider_name="custom")
    orchestrator.provider = provider
    orchestrator.analyst.provider = provider
    orchestrator.healer.provider = provider

    # Subcaso 3.1: Seletor de descrição quebrado
    fail_script = TestFailure(
        title="[US-TRN-01] Deve preencher o formulário de transação com dados válidos",
        file_path="tests/transactions.spec.ts",
        line_number=35,
        error_message="TimeoutError: locator.fill: Timeout 10000ms exceeded waiting for locator('input[name=desc]')",
        stack_trace="pages/TransactionsPage.ts:44:15"
    )

    # Subcaso 3.2: Bug de validação de valor negativo
    fail_bug = TestFailure(
        title="[US-TRN-01] Deve impedir cadastro de transação com valor zero ou negativo",
        file_path="tests/transactions.spec.ts",
        line_number=52,
        error_message="Error: expect(toastError).toBeVisible() failed. Element not visible within 5000ms.",
        stack_trace="tests/transactions.spec.ts:60:5"
    )

    orchestrator.test_runner.run_tests = lambda test_filter=None: TestRunResult(
        passed=False,
        total_tests=2,
        failed_tests=2,
        failures=[fail_script, fail_bug]
    )

    # Mock de verificação e persistência git
    orchestrator.verifier.run = MagicMock(return_value={"verified": True, "message": "Playwright test passed"})
    orchestrator.git_manager.is_git_repository = MagicMock(return_value=True)
    orchestrator.git_manager.session_branch = "fix/self-healing/trn-run-1"
    orchestrator.git_manager.ensure_session_branch = MagicMock(return_value="fix/self-healing/trn-run-1")
    orchestrator.git_manager.create_healing_branch = MagicMock(return_value="fix/self-healing/trn-run-1")
    orchestrator.git_manager.commit_file = MagicMock(return_value=True)
    orchestrator.git_manager.commit_changes = MagicMock(return_value=True)
    orchestrator.git_manager.push_and_create_pr = MagicMock(return_value="https://github.com/empresa/finance-app/pull/43")

    passed = orchestrator.run_pipeline(test_filter="transactions.spec.ts")

    result = {
        "scenario": 3,
        "name": "Funcionalidade com Casos Mistos (Autocura + Bloqueio de Bug)",
        "pipeline_passed": passed,
        "healed_count": len(orchestrator.healed_tests),
        "system_bugs_count": len(orchestrator.system_bugs),
        "assertiveness_ok": (not passed) and (len(orchestrator.healed_tests) == 1) and (len(orchestrator.system_bugs) == 1)
    }

    print("\n📋 Validação do Cenário 3:")
    print(f"   • Pipeline Reprovada Devido ao Bug de Produto: {not passed}")
    print(f"   • Script Válido Autocurado com Sucesso: {len(orchestrator.healed_tests) == 1}")
    print(f"   • Bug Real de Sistema Bloqueado e Relatado: {len(orchestrator.system_bugs) == 1}")
    print(f"   • Assertividade: {'✅ 100% CORRETO' if result['assertiveness_ok'] else '❌ FALHA'}")

    return result


if __name__ == "__main__":
    run_scenario_3()
