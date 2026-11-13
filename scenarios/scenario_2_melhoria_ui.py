"""
Cenário 2: Melhoria de Funcionalidade / Refatoração de Interface (Autocurável)
----------------------------------------------------------------------------
Referência: STRIPS_US-CFG-01_alternar_tema_aparencia.md
Descrição:
O time de frontend refatorou o componente de tema escuro para um botão acessível Radix UI:
<button role="switch" aria-label="Alternar tema escuro" data-testid="theme-toggle">.
O teste Playwright antigo quebrava procurando pelo seletor obsoleto '#btn-theme-dark'.

Comportamento Esperado do Mecanismo:
1. AnalystAgent consulta STRIPS_US-CFG-01 e a User Story US-CFG-01.
2. Constata que a funcionalidade de alternar tema está presente e cumpre a regra de negócio,
   tendo sofrido apenas uma mutação no identificador do DOM.
3. Classifica formalmente como SCRIPT_DEFECT (ação: HEAL_SCRIPT).
4. O HealerAgent sintetiza novo seletor semântico com getByRole('switch', ...).
5. O VerifierAgent audita as asserções e confirma a aprovação do teste.
6. O GitManager comita na branch de cura e a pipeline é APROVADA.
"""

import sys
from pathlib import Path
from typing import Dict, Any
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import TestFailure, TestRunResult
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider


class Scenario2MockProvider(BaseLLMProvider):
    def __init__(self):
        super().__init__(model="mock-gemini-healer")

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        # Resposta do AnalystAgent diagnosticando SCRIPT_DEFECT
        if "Analista" in system_prompt or "Oráculo" in system_prompt:
            return """
            ```json
            {
              "failure_type": "SCRIPT_DEFECT",
              "confidence_score": 0.96,
              "action_required": "HEAL_SCRIPT",
              "specification_reference": "US-CFG-01 / STRIPS_US-CFG-01",
              "target_file": "pages/SettingsPage.ts",
              "broken_locator_or_assertion": "this.darkModeToggle = page.locator('#btn-theme-dark')",
              "root_cause_explanation": "O identificador '#btn-theme-dark' tornou-se obsoleto após refatoração do componente para o padrão de acessibilidade Radix UI switch.",
              "triage_report": {
                "where": "Tela de Configurações - Alternador de Aparência",
                "how": "TimeoutError: locator.click: Timeout 10000ms exceeded looking for #btn-theme-dark",
                "why": "A funcionalidade de alternância de tema existe e atende à US-CFG-01. Trata-se de evolução pretendida de interface. O script de automação necessita de atualização de seletor."
              },
              "healing_recommendations": "Substituir seletor por page.getByRole('switch', { name: /alternar tema|tema escuro|dark/i })"
            }
            ```
            """
        # Resposta do HealerAgent gerando o patch semântico
        return """
        ```typescript
        // Código curado em pages/SettingsPage.ts
        export class SettingsPage extends BasePage {
          constructor(page: Page) {
            super(page);
            this.darkModeToggle = page.getByRole('switch', { name: /alternar tema escuro|tema/i });
          }
        }
        ```
        """

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "MockHealer", "model": self.model, "configured": True}


def run_scenario_2() -> Dict[str, Any]:
    print("\n" + "="*60)
    print("🧪 EXECUTANDO CENÁRIO 2: Melhoria de Interface (Falha de Script Autocurável)")
    print("="*60)

    provider = Scenario2MockProvider()
    orchestrator = SelfHealingOrchestrator(provider_name="custom")
    orchestrator.provider = provider
    orchestrator.analyst.provider = provider
    orchestrator.healer.provider = provider

    # Simulação da falha de seletor obsoleto
    failure = TestFailure(
        title="[US-CFG-01] Deve ativar e alternar o Modo Escuro",
        file_path="tests/settings.spec.ts",
        line_number=26,
        error_message="TimeoutError: locator.click: Timeout 10000ms exceeded. Call log: waiting for locator('#btn-theme-dark')",
        stack_trace="""
            at SettingsPage.toggleDarkMode (pages/SettingsPage.ts:33:31)
            at tests/settings.spec.ts:26:24
        """
    )

    orchestrator.test_runner.run_tests = lambda test_filter=None: TestRunResult(
        passed=False,
        total_tests=1,
        failed_tests=1,
        failures=[failure]
    )

    # Mock de verificação e persistência git
    orchestrator.verifier.run = MagicMock(return_value={"verified": True, "message": "Playwright test passed"})
    orchestrator.git_manager.is_git_repository = MagicMock(return_value=True)
    orchestrator.git_manager.session_branch = "fix/self-healing/cfg-run-1"
    orchestrator.git_manager.ensure_session_branch = MagicMock(return_value="fix/self-healing/cfg-run-1")
    orchestrator.git_manager.create_healing_branch = MagicMock(return_value="fix/self-healing/cfg-run-1")
    orchestrator.git_manager.commit_file = MagicMock(return_value=True)
    orchestrator.git_manager.commit_changes = MagicMock(return_value=True)
    orchestrator.git_manager.push_and_create_pr = MagicMock(return_value="https://github.com/empresa/finance-app/pull/42")

    passed = orchestrator.run_pipeline(test_filter="settings.spec.ts")

    result = {
        "scenario": 2,
        "name": "Melhoria de UI / Seletor Obsoleto (Autocurável)",
        "pipeline_passed": passed,
        "healed_count": len(orchestrator.healed_tests),
        "system_bugs_count": len(orchestrator.system_bugs),
        "assertiveness_ok": passed and (len(orchestrator.healed_tests) == 1) and (len(orchestrator.system_bugs) == 0)
    }

    print("\n📋 Validação do Cenário 2:")
    print(f"   • Pipeline Aprovada após Cura: {passed}")
    print(f"   • Script Autocurado com Sucesso: {len(orchestrator.healed_tests) == 1}")
    print(f"   • Zero Bugs Reais Falsamente Reportados: {len(orchestrator.system_bugs) == 0}")
    print(f"   • Assertividade: {'✅ 100% CORRETO' if result['assertiveness_ok'] else '❌ FALHA'}")

    return result


if __name__ == "__main__":
    run_scenario_2()
