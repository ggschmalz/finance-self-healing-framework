import os
from typing import Optional
from providers.base_provider import BaseLLMProvider


class GeminiLLMProvider(BaseLLMProvider):
    """
    Provedor para Google Gemini (compatível com google-genai e google-generativeai).
    Modelos sugeridos: gemini-1.5-pro, gemini-2.0-flash, gemini-2.5-pro, gemini-1.5-flash.
    """

    def __init__(self, model: str = "gemini-1.5-pro", api_key: Optional[str] = None):
        key = api_key or os.getenv("GEMINI_API_KEY", "")
        super().__init__(model=model, api_key=key)

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        if not self.is_available():
            return self._fallback_response(system_prompt, user_prompt, "GEMINI_API_KEY ausente")

        # Tentativa 1: Novo SDK oficial `google.genai`
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=self.api_key)
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=temperature,
                max_output_tokens=max_tokens
            )
            response = client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=config
            )
            return response.text or ""
        except ImportError:
            pass
        except Exception as e:
            # Fallback para o SDK anterior ou erro capturado
            return f"[Gemini API Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))

        # Tentativa 2: SDK legado `google.generativeai`
        try:
            import google.generativeai as legacy_genai

            legacy_genai.configure(api_key=self.api_key)
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
            model_instance = legacy_genai.GenerativeModel(
                model_name=self.model,
                system_instruction=system_prompt,
                generation_config=generation_config
            )
            response = model_instance.generate_content(user_prompt)
            return response.text or ""
        except ImportError:
            return self._fallback_response(
                system_prompt,
                user_prompt,
                "SDKs google-genai ou google-generativeai não estão instalados"
            )
        except Exception as e:
            return f"[Gemini Legacy SDK Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))
