import sys
from pathlib import Path
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

# Ensure framework root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from providers.base_provider import BaseLLMProvider
from providers.factory import get_llm_provider


class BaseAgent(ABC):
    """
    Classe base para todos os agentes inteligentes do SMA.
    Totalmente agnóstica de LLM: delega a geração para um BaseLLMProvider
    (Gemini, OpenAI, Claude, GitHub Copilot ou customizado).
    """

    def __init__(self, name: str, role: str, provider: Optional[BaseLLMProvider] = None):
        self.name = name
        self.role = role
        self.provider = provider or get_llm_provider()

    def set_provider(self, provider: BaseLLMProvider) -> None:
        """
        Permite alterar dinamicamente o provedor do agente em tempo de execução.
        """
        self.provider = provider

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 4096
    ) -> str:
        """
        Gera uma resposta invocando o provedor de LLM configurado.
        """
        return self.provider.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

    def get_provider_info(self) -> Dict[str, Any]:
        """
        Retorna informações sobre o provedor e modelo associados ao agente.
        """
        return self.provider.get_info()

    @abstractmethod
    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa a tarefa especializada do agente sobre o contexto recebido.
        """
        pass
