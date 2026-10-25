from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseLLMProvider(ABC):
    """
    Interface abstrata para provedores de IA generativa (LLMs).
    Garante que todos os provedores implementem a mesma interface
    de geração de texto e diagnóstico, tornando o framework agnóstico.
    """

    def __init__(self, model: str, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        """
        Executa a inferência no modelo de linguagem com prompts de sistema e usuário.
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Verifica se as credenciais ou endpoints necessários estão configurados.
        """
        pass

    def get_info(self) -> Dict[str, Any]:
        """
        Retorna metadados descritivos sobre o provedor ativo.
        """
        return {
            "provider": self.__class__.__name__,
            "model": self.model,
            "configured": self.is_available(),
            "base_url": self.base_url
        }

    def _fallback_response(self, system_prompt: str, user_prompt: str, reason: str = "") -> str:
        """
        Resposta heurística de segurança quando o provedor não está configurado ou ocorre erro de conexão.
        """
        warning = f" ({reason})" if reason else ""
        return (
            f"# [Simulação Heurística / Fallback]{warning}\n"
            f"O provedor {self.__class__.__name__} (modelo: {self.model}) não pôde se comunicar com o serviço.\n"
            f"Certifique-se de configurar a chave de API correspondente nas variáveis de ambiente."
        )
