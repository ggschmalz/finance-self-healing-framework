import sys
from pathlib import Path
from typing import Dict, Any, List

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import MAX_HEALING_ATTEMPTS, AUTO_CREATE_PR
from tools.test_runner import PlaywrightTestRunner, TestFailure
from tools.git_manager import GitManager
from agents.analyst_agent import AnalystAgent
from agents.healer_agent import HealerAgent
from agents.verifier_agent import VerifierAgent
from providers.factory import get_llm_provider, BaseLLMProvider


class SelfHealingOrchestrator:
    """
    Orquestrador Central do Sistema Multiagentes de Self-Healing:
    Gerencia o ciclo de vida da execução de testes, detecção de quebras,
    coordenação dos agentes e persistência das correções via Git/PR.
    """

    def __init__(self, provider_name: str = None, model: str = None):
        self.provider: BaseLLMProvider = get_llm_provider(provider_name=provider_name, model=model)
        self.test_runner = PlaywrightTestRunner()
        self.git_manager = GitManager()
        self.analyst = AnalystAgent(provider=self.provider)
        self.healer = HealerAgent(provider=self.provider)
        self.verifier = VerifierAgent(test_runner=self.test_runner, provider=self.provider)

    def run_pipeline(self, test_filter: str = None) -> bool:
        provider_info = self.provider.get_info()
        print("==================================================")
        print("🚀 [Orchestrator] Iniciando Execução da Suíte de Testes E2E")
        print(f"🤖 [LLM Provider] {provider_info['provider']} | Modelo: {provider_info['model']} (Configurado: {provider_info['configured']})")
        print("==================================================")

        # 1. Execução Inicial dos Testes
        initial_result = self.test_runner.run_tests(test_filter=test_filter)

        if initial_result.passed:
            print("\n✅ [Orchestrator] Todos os testes passaram! Nenhuma autocura necessária.")
            return True

        print(f"\n⚠️ [Orchestrator] {len(initial_result.failures)} teste(s) falharam.")
        print("🔧 Iniciando ciclo autônomo de Self-Healing...")

        all_healed = True

        for idx, failure in enumerate(initial_result.failures, 1):
            print(f"\n--------------------------------------------------")
            print(f"🔍 [Orchestrator] Tratando Falha #{idx}: {failure.title}")
            print(f"--------------------------------------------------")

            success = self._heal_failure(failure)
            if not success:
                all_healed = False

        print("\n==================================================")
        if all_healed:
            print("🎉 [Orchestrator] Todas as falhas foram corrigidas e validadas com sucesso!")
        else:
            print("❌ [Orchestrator] Uma ou mais falhas não puderam ser curadas automaticamente.")
        print("==================================================")

        return all_healed

    def _heal_failure(self, failure: TestFailure) -> bool:
        for attempt in range(1, MAX_HEALING_ATTEMPTS + 1):
            print(f"\n🔁 Tentativa de Autocura {attempt}/{MAX_HEALING_ATTEMPTS}")

            # Passo 1: Análise de Causa Raiz
            print(f"🤖 [1/3] Acionando {self.analyst.name}...")
            analysis_result = self.analyst.run({"failure": failure})

            if analysis_result.get("status") != "success":
                print(f"❌ Falha no diagnóstico: {analysis_result.get('message')}")
                continue

            print(f"📋 Diagnóstico concluído para: {analysis_result.get('target_file')}")

            # Passo 2: Geração da Correção
            print(f"🤖 [2/3] Acionando {self.healer.name}...")
            healer_result = self.healer.run(analysis_result)

            if healer_result.get("status") != "success":
                print(f"❌ Falha na geração da cura: {healer_result.get('message')}")
                continue

            # Passo 3: Verificação Empírica
            print(f"🤖 [3/3] Acionando {self.verifier.name}...")
            verification_result = self.verifier.run(healer_result)

            if verification_result.get("verified"):
                print(f"✨ [Sucesso] Falha corrigida com sucesso na tentativa {attempt}!")

                # Persistência via Git e PR
                if AUTO_CREATE_PR:
                    self._persist_fix(failure.title, analysis_result.get("analysis", ""))

                return True
            else:
                print(f"⚠️ [Tentativa {attempt}] Verificação rejeitou ou teste continuou falhando.")

        return False

    def _persist_fix(self, test_title: str, diagnostic: str):
        print("\n📦 [Git Manager] Persistindo correção no repositório...")
        branch = self.git_manager.create_healing_branch(test_title)
        committed = self.git_manager.commit_changes(
            f"fix(e2e): self-healing aplicado para '{test_title}'"
        )
        if committed:
            pr_body = (
                "## 🤖 Autocura Aplicada Automaticamente (Self-Healing SMA)\n\n"
                f"**Teste Afetado:** `{test_title}`\n\n"
                "### 🔍 Diagnóstico do Agente Analista\n"
                f"{diagnostic}\n\n"
                "### ✅ Validação Empírica\n"
                "O Agente Revisor reexecutou a suíte Playwright e confirmou a aprovação do teste."
            )
            self.git_manager.push_and_create_pr(
                branch=branch,
                title=f"fix(e2e): self-healing para {test_title}",
                body=pr_body
            )
