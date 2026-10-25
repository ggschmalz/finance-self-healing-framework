import os
from typing import Optional
from providers.base_provider import BaseLLMProvider


class CopilotLLMProvider(BaseLLMProvider):
    """
    Provedor para GitHub Copilot / GitHub Models.
    Utiliza o endpoint do GitHub Models (Azure AI / GitHub Copilot inference)
    ou proxies/endpoints locais compatíveis com a OpenAI API.
    
    Autenticação:
      - COPILOT_API_KEY ou GITHUB_TOKEN ou GH_TOKEN
    Endpoint Padrão:
      - https://models.inference.ai.azure.com
      - Customizável via COPILOT_BASE_URL ou GITHUB_MODELS_BASE_URL
    Modelos comuns:
      - gpt-4o, gpt-4o-mini, o1, Claude-3.5-Sonnet, Meta-Llama-3.1-70B-Instruct
    """

    DEFAULT_ENDPOINT = "https://models.inference.ai.azure.com"

    def __init__(self, model: str = "gpt-4o", api_key: Optional[str] = None, base_url: Optional[str] = None):
        key = (
            api_key
            or os.getenv("COPILOT_API_KEY")
            or os.getenv("GITHUB_TOKEN")
            or os.getenv("GH_TOKEN", "")
        )
        url = (
            base_url
            or os.getenv("COPILOT_BASE_URL")
            or os.getenv("GITHUB_MODELS_BASE_URL")
            or self.DEFAULT_ENDPOINT
        )
        super().__init__(model=model, api_key=key, base_url=url)

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        if not self.is_available():
            return self._fallback_response(
                system_prompt,
                user_prompt,
                "Token de acesso ausente (defina COPILOT_API_KEY ou GITHUB_TOKEN)"
            )

        try:
            import openai

            client = openai.OpenAI(
                base_url=self.base_url,
                api_key=self.api_key
            )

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
            return self._fallback_response(
                system_prompt,
                user_prompt,
                "Pacote 'openai' não está instalado para conexão com GitHub Models / Copilot"
            )
        except Exception as e:
            return f"[GitHub Copilot / Models API Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))
