import os
import sys
from typing import Optional, List
from providers.base_provider import BaseLLMProvider


class GeminiLLMProvider(BaseLLMProvider):
    """
    Provedor para Google Gemini (compatível com google-genai e google-generativeai).
    Modelos de alta cota e baixo consumo: gemini-3.1-flash-lite, gemini-3.5-flash-lite, gemini-2.5-flash-lite.
    """

    def __init__(self, model: str = "gemini-3.1-flash-lite", api_key: Optional[str] = None):
        raw_key = api_key or os.getenv("GEMINI_API_KEY", "")
        clean_key = raw_key.strip().strip('"').strip("'") if raw_key else ""
        super().__init__(model=model, api_key=clean_key)

    def is_available(self) -> bool:
        return bool(self.api_key)

    def _get_candidate_models(self) -> List[str]:
        candidates = [
            self.model,
            "gemini-3.1-flash-lite",
            "gemini-3.5-flash-lite",
            "gemini-2.5-flash-lite",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-flash"
        ]
        seen = set()
        deduped = []
        for m in candidates:
            if m and m not in seen:
                seen.add(m)
                deduped.append(m)
        return deduped

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        if not self.is_available():
            print("⚠️ [GeminiLLMProvider] Chave GEMINI_API_KEY ausente no ambiente.", file=sys.stderr)
            return self._fallback_response(system_prompt, user_prompt, "GEMINI_API_KEY ausente")

        models_to_try = self._get_candidate_models()
        last_error = ""

        # Tentativa 1: Novo SDK oficial `google.genai`
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=self.api_key)
            for model_name in models_to_try:
                try:
                    config = types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                        max_output_tokens=max_tokens
                    )
                    response = client.models.generate_content(
                        model=model_name,
                        contents=user_prompt,
                        config=config
                    )
                    if response and response.text:
                        return response.text
                except Exception as e:
                    last_error = f"{type(e).__name__}: {str(e)}"
                    print(f"⚠️ [GeminiLLMProvider] google.genai com modelo '{model_name}' falhou: {last_error}", file=sys.stderr)
        except ImportError:
            pass
        except Exception as e:
            last_error = f"Setup google.genai falhou: {str(e)}"
            print(f"⚠️ [GeminiLLMProvider] {last_error}", file=sys.stderr)

        # Tentativa 2: SDK legado `google.generativeai`
        try:
            import google.generativeai as legacy_genai

            legacy_genai.configure(api_key=self.api_key)
            for model_name in models_to_try:
                try:
                    generation_config = {
                        "temperature": temperature,
                        "max_output_tokens": max_tokens,
                    }
                    model_instance = legacy_genai.GenerativeModel(
                        model_name=model_name,
                        system_instruction=system_prompt,
                        generation_config=generation_config
                    )
                    response = model_instance.generate_content(user_prompt)
                    if response and response.text:
                        return response.text
                except Exception as e:
                    last_error = f"{type(e).__name__}: {str(e)}"
                    print(f"⚠️ [GeminiLLMProvider] google.generativeai com modelo '{model_name}' falhou: {last_error}", file=sys.stderr)
        except ImportError:
            pass
        except Exception as e:
            last_error = f"Setup google.generativeai falhou: {str(e)}"
            print(f"⚠️ [GeminiLLMProvider] {last_error}", file=sys.stderr)

        # Tentativa 3: Chamada direta via HTTP REST (biblioteca padrão urllib, sem dependência de SDK)
        import urllib.request
        import json

        rest_models = [m if m.startswith("models/") else f"models/{m}" for m in models_to_try]
        for m in rest_models:
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/{m}:generateContent?key={self.api_key}"
            payload_dict = {
                "contents": [{"parts": [{"text": user_prompt}]}],
                "generationConfig": {
                    "temperature": temperature,
                    "maxOutputTokens": max_tokens
                }
            }
            if system_prompt:
                payload_dict["systemInstruction"] = {
                    "parts": [{"text": system_prompt}]
                }
            req = urllib.request.Request(
                endpoint,
                data=json.dumps(payload_dict).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    resp_json = json.loads(resp.read().decode("utf-8"))
                    candidates = resp_json.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            return parts[0]["text"]
            except Exception as e:
                last_error = f"HTTP REST com '{m}' falhou: {str(e)}"
                print(f"⚠️ [GeminiLLMProvider] {last_error}", file=sys.stderr)

        print(f"❌ [GeminiLLMProvider] Todas as tentativas falharam. Erro: {last_error}", file=sys.stderr)
        return self._fallback_response(system_prompt, user_prompt, last_error or "Erro ao invocar Gemini API")
