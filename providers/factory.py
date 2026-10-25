import os
from typing import Optional

from providers.base_provider import BaseLLMProvider
from providers.gemini_provider import GeminiLLMProvider
from providers.openai_provider import OpenAILLMProvider
from providers.claude_provider import ClaudeLLMProvider
from providers.copilot_provider import CopilotLLMProvider
from providers.custom_provider import CustomOpenAICompatibleProvider


DEFAULT_MODELS = {
    "gemini": "gemini-1.5-pro",
    "openai": "gpt-4o",
    "claude": "claude-3-5-sonnet-20241022",
    "anthropic": "claude-3-5-sonnet-20241022",
    "copilot": "gpt-4o",
    "github": "gpt-4o",
    "github-models": "gpt-4o",
    "custom": "local-model"
}


class LLMProviderFactory:
    """
    Fábrica agnóstica para instanciação de provedores de IA.
    Suporta Gemini, OpenAI, Claude, GitHub Copilot e provedores customizados.
    """

    @staticmethod
    def create_provider(
        provider_name: Optional[str] = None,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ) -> BaseLLMProvider:
        # Se não fornecido, busca na variável de ambiente ou auto-detecta
        name = (provider_name or os.getenv("LLM_PROVIDER", "")).strip().lower()

        if not name:
            name = LLMProviderFactory.auto_detect_provider()

        target_model = model or os.getenv("SELF_HEALING_MODEL") or os.getenv("LLM_MODEL") or DEFAULT_MODELS.get(name, "gpt-4o")

        if name in ("gemini", "google"):
            return GeminiLLMProvider(model=target_model, api_key=api_key)

        elif name in ("openai", "chatgpt"):
            return OpenAILLMProvider(model=target_model, api_key=api_key, base_url=base_url)

        elif name in ("claude", "anthropic"):
            return ClaudeLLMProvider(model=target_model, api_key=api_key)

        elif name in ("copilot", "github", "github-models"):
            return CopilotLLMProvider(model=target_model, api_key=api_key, base_url=base_url)

        elif name in ("custom", "ollama", "local", "openai-compatible"):
            return CustomOpenAICompatibleProvider(model=target_model, api_key=api_key, base_url=base_url)

        else:
            # Fallback seguro para Gemini ou OpenAI
            return GeminiLLMProvider(model=target_model, api_key=api_key)

    @staticmethod
    def auto_detect_provider() -> str:
        """
        Auto-detecta o provedor mais provável baseado nas variáveis de ambiente preenchidas.
        """
        if os.getenv("GEMINI_API_KEY"):
            return "gemini"
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        if os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY"):
            return "claude"
        if os.getenv("COPILOT_API_KEY"):
            return "copilot"
        return "gemini"


def get_llm_provider(
    provider_name: Optional[str] = None,
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None
) -> BaseLLMProvider:
    """
    Função utilitária global para obter uma instância configurada do provedor de LLM.
    """
    return LLMProviderFactory.create_provider(
        provider_name=provider_name,
        model=model,
        api_key=api_key,
        base_url=base_url
    )
