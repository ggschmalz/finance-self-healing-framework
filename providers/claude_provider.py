import os
from typing import Optional
from providers.base_provider import BaseLLMProvider


class ClaudeLLMProvider(BaseLLMProvider):
    """
    Provedor para Anthropic Claude (Claude 3.5 Sonnet, Claude 3.7 Sonnet, Claude 3 Haiku, etc.).
    Utiliza o SDK oficial 'anthropic'.
    """

    def __init__(self, model: str = "claude-3-5-sonnet-20241022", api_key: Optional[str] = None):
        key = api_key or os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY", "")
        super().__init__(model=model, api_key=key)

    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 4096) -> str:
        if not self.is_available():
            return self._fallback_response(
                system_prompt,
                user_prompt,
                "ANTHROPIC_API_KEY ou CLAUDE_API_KEY ausente"
            )

        try:
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)
            message = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )

            # Extrai o texto dos blocos de conteúdo da resposta
            text_parts = []
            for block in message.content:
                if hasattr(block, "text"):
                    text_parts.append(block.text)
                elif isinstance(block, dict) and "text" in block:
                    text_parts.append(block["text"])

            return "\n".join(text_parts)

        except ImportError:
            return self._fallback_response(
                system_prompt,
                user_prompt,
                "Pacote 'anthropic' não está instalado (pip install anthropic)"
            )
        except Exception as e:
            return f"[Claude API Error: {str(e)}]\n" + self._fallback_response(system_prompt, user_prompt, str(e))
