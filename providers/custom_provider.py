import os
from typing import Optional
from providers.base_provider import BaseLLMProvider


class CustomOpenAICompatibleProvider(BaseLLMProvider):
    """
    Provedor genérico para qualquer LLM com API compatível com OpenAI:
    - Ollama (http://localhost:11434/v1)
    - vLLM
    - LM Studio (http://localhost:1234/v1)
    - LiteLLM Proxy
    - Provedores de nuvem privada / self-hosted
    """

    def __init__(self, model: str = "custom-model", api_key: Optional[str] = None, base_url: Optional[str] = None):
        key = api_key or os.getenv("CUSTOM_LLM_API_KEY") or os.getenv("LLM_API_KEY", "not-needed")
        url = base_url or os.getenv("CUSTOM_LLM_BASE_URL") or os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
        super().__init__(model=model, api_key=key, base_url=url)

    def is_available(self) -> bool:
        return bool(self.base_url)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        try:
            import openai

            client = openai.OpenAI(
                base_url=self.base_url,
                api_key=self.api_key or "dummy-key"
            )

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content or ""

        except ImportError:
            return self._fallback_response(system_prompt, user_prompt, "Pacote 'openai' não está instalado")
        except Exception as e:
            return f"[Custom LLM Provider Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))
