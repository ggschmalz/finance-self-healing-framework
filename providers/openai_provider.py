import os
from typing import Optional
from providers.base_provider import BaseLLMProvider


class OpenAILLMProvider(BaseLLMProvider):
    """
    Provedor oficial para OpenAI (GPT-4o, GPT-4o-mini, o1, o3-mini, etc.).
    Também aceita OPENAI_BASE_URL para proxies corporativos ou endpoints compatíveis.
    """

    def __init__(self, model: str = "gpt-4o", api_key: Optional[str] = None, base_url: Optional[str] = None):
        key = api_key or os.getenv("OPENAI_API_KEY", "")
        url = base_url or os.getenv("OPENAI_BASE_URL", None)
        super().__init__(model=model, api_key=key, base_url=url)

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        if not self.is_available():
            return self._fallback_response(system_prompt, user_prompt, "OPENAI_API_KEY ausente")

        try:
            import openai

            client_kwargs = {"api_key": self.api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url

            client = openai.OpenAI(**client_kwargs)

            # Para modelos de reasoning como 'o1' ou 'o3-mini', temperature pode não ser suportada
            is_reasoning_model = any(self.model.startswith(prefix) for prefix in ["o1", "o3"])
            create_params = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            }
            if not is_reasoning_model:
                create_params["temperature"] = temperature
                create_params["max_tokens"] = max_tokens

            response = client.chat.completions.create(**create_params)
            return response.choices[0].message.content or ""

        except ImportError:
            return self._fallback_response(system_prompt, user_prompt, "Pacote 'openai' não está instalado")
        except Exception as e:
            return f"[OpenAI API Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))
