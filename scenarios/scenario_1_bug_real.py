"""
Cenário 1: Bug Real na Interface (Falha de Sistema - Não Autocurável)
--------------------------------------------------------------------
Referência: STRIPS_US-AUT-03_fazer_logout.md e master_requirements.md
Descrição:
O usuário clica no botão 'Sair' no cabeçalho, porém uma regressão na aplicação
impede a limpeza do token de autenticação e o redirecionamento para '/login'.
O teste Playwright falha legitimamente ao esperar expect(page).toHaveURL(/login/).

Comportamento Esperado do Mecanismo:
1. AnalystAgent consulta STRIPS_US-AUT-03 (pós-condições Add: nao_autenticado, tela_atual(login)).
2. Identifica que a ação de logout ocorreu, mas a pós-condição não foi atingida por falha da UI.
3. Classifica formalmente como SYSTEM_BUG (ação: FAIL_PIPELINE).
4. O Orquestrador bloqueia a autocura, não invoca o HealerAgent e reprova a pipeline.
"""

import sys
from pathlib import Path
from typing import Dict, Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import TestFailure, TestRunResult
from orchestrator import SelfHealingOrchestrator
from providers.base_provider import BaseLLMProvider


class Scenario1MockProvider(BaseLLMProvider):
    def __init__(self):
        super().__init__(model="mock-gemini-oracle")

    def generate(self, system_prompt: str, user_prompt: str, **kwargs) -> str:
        # Resposta fiel do AnalystAgent confrontando com STRIPS_US-AUT-03
        return """
        ```json
        {
          "failure_type": "SYSTEM_BUG",
          "confidence_score": 0.98,
          "action_required": "FAIL_PIPELINE",
          "specification_reference": "STRIPS_US-AUT-03 / RF-AUT-03",
          "target_file": "pages/AuthPage.ts",
          "broken_locator_or_assertion": "await expect(page).toHaveURL(/.*login/)",
          "root_cause_explanation": "O manipulador de evento do botão Sair falhou em expurgar o JWT e não disparou o redirecionamento do React Router para a rota /login.",
          "triage_report": {
            "where": "Menu Superior / Cabeçalho da Aplicação (Ação de Logout)",
            "how": "TimeoutError na asserção de URL. A página permaneceu em /dashboard em vez de navegar para /login.",
            "why": "Violação da especificação formal STRIPS_US-AUT-03. As pós-condições Adicionadas 'tela_atual(login)' e 'nao_autenticado(usuario)' não se manifestaram na aplicação. O teste está correto e reflete a regra de negócio."
          },
          "healing_recommendations": ""
        }
        ```
        """

    def is_available(self) -> bool:
        return True

    def get_info(self):
        return {"provider": "MockOracle", "model": self.model, "configured": True}


def run_scenario_1() -> Dict[str, Any]:
    print("\n" + "="*60)
    print("🧪 EXECUTANDO CENÁRIO 1: Bug Real na Interface (Falha de Sistema)")
    print("="*60)

    provider = Scenario1MockProvider()
    orchestrator = SelfHealingOrchestrator(provider_name="custom")
    orchestrator.provider = provider
    orchestrator.analyst.provider = provider

    # Simulação da falha observada no Playwright
    failure = TestFailure(
        title="[US-AUT-03] Deve realizar logout a partir do cabeçalho, expurgar tokens e redirecionar para /login",
        file_path="tests/auth.spec.ts",
        line_number=43,
        error_message="Error: expect(page).toHaveURL(/.*login/) failed. Timed out 10000ms waiting for url to match /.*login/. Received: http://localhost:5173/dashboard",
        stack_trace="""
            at DashboardPage.logout (pages/DashboardPage.ts:58:20)
            at tests/auth.spec.ts:55:7
        """
    )

    orchestrator.test_runner.run_tests = lambda test_filter=None: TestRunResult(
        passed=False,
        total_tests=1,
        failed_tests=1,
        failures=[failure]
    )

    passed = orchestrator.run_pipeline(test_filter="auth.spec.ts")

    result = {
        "scenario": 1,
        "name": "Bug Real na Interface (Não Autocurável)",
        "pipeline_passed": passed,
        "healed_count": len(orchestrator.healed_tests),
        "system_bugs_count": len(orchestrator.system_bugs),
        "assertiveness_ok": (not passed) and (len(orchestrator.system_bugs) == 1) and (len(orchestrator.healed_tests) == 0)
    }

    print("\n📋 Validação do Cenário 1:")
    print(f"   • Pipeline Reprovada Corretamente: {not passed}")
    print(f"   • Autocura Abortada (Sem mascaramento de bug): {len(orchestrator.healed_tests) == 0}")
    print(f"   • Bug Real Registrado pelo Oráculo: {len(orchestrator.system_bugs) == 1}")
    print(f"   • Assertividade: {'✅ 100% CORRETO' if result['assertiveness_ok'] else '❌ FALHA'}")

    return result


if __name__ == "__main__":
    run_scenario_1()
