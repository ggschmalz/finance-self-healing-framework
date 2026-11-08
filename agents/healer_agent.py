import re
import sys
from pathlib import Path
from typing import Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.base_agent import BaseAgent
from providers.base_provider import BaseLLMProvider


class HealerAgent(BaseAgent):
    """
    Agente Desenvolvedor / Corretor (Self-Healing Coder):
    Recebe o diagnóstico do Analista e produz a correção resiliente do código,
    adotando as melhores práticas do Playwright (User-facing locators, getByRole,
    filtros semânticos, esperas explícitas inteligentes).
    """

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        super().__init__(
            name="HealerAgent",
            role="Autonomous Test Code Repair and Refactoring",
            provider=provider
        )

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        target_file = context.get("target_file")
        target_code = context.get("target_code", "")
        analysis = context.get("analysis", "")

        # Fallback: if target_code is missing but target_file is provided, read from disk
        if target_file and not target_code:
            from config import AUTOMATION_DIR
            p = Path(target_file)
            if not p.is_absolute():
                p = AUTOMATION_DIR / p
            if p.exists():
                try:
                    target_code = p.read_text(encoding="utf-8")
                except Exception:
                    pass

        if not target_file or not target_code:
            return {"status": "error", "message": "Arquivo ou código alvo não encontrado."}

        system_prompt = (
            "Você é o Agente Desenvolvedor de Autocura (Self-Healing Coder).\n"
            "Sua responsabilidade é reescrever o arquivo de teste ou Page-Object corrigindo a falha diagnosticada.\n"
            "DIRETRIZES FUNDAMENTAIS:\n"
            "1. Priorize localizadores semânticos e resilientes do Playwright (getByRole, getByLabel, getByText com regex case-insensitive).\n"
            "2. Mantenha o padrão arquitetural Page Object Model e AAA (Arrange, Act, Assert).\n"
            "3. NÃO utilize sleeps rígidos (como page.waitForTimeout).\n"
            "4. Retorne APENAS o código TypeScript completo e corrigido do arquivo, envolvido estritamente em um bloco de código markdown ```typescript ... ```."
        )

        user_prompt = (
            f"Relatório de Diagnóstico do Analista:\n{analysis}\n\n"
            f"Caminho do Arquivo: {target_file}\n"
            f"Código Atual do Arquivo:\n```typescript\n{target_code}\n```"
        )

        response = self.generate(system_prompt, user_prompt)
        healed_code = self._extract_code(response, target_code)

        return {
            "status": "success",
            "target_file": target_file,
            "original_code": target_code,
            "healed_code": healed_code,
            "explanation": response[:300]
        }

    def _extract_code(self, response: str, original_fallback: str) -> str:
        pattern = r"```(?:typescript|ts)?\s*(.*?)\s*```"
        match = re.search(pattern, response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return original_fallback
