import re
import sys
from pathlib import Path
from typing import Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.base_agent import BaseAgent
from providers.base_provider import BaseLLMProvider
from config import AUTOMATION_DIR, PAGES_DIR


class AnalystAgent(BaseAgent):
    """
    Agente Analista (Triage & Root Cause Analyst):
    Analisa a falha do teste, stack trace, locator quebrado e identifica
    o arquivo Page-Object ou Spec que necessita de intervenção.
    """

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        super().__init__(
            name="AnalystAgent",
            role="Triage and Failure Root-Cause Diagnosis",
            provider=provider
        )

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        failure = context.get("failure")
        if not failure:
            return {"status": "error", "message": "Nenhuma falha fornecida para análise."}

        # Identify target files mentioned in the stack trace
        target_file = None
        code_context = ""
        
        # Look for Page-Object or Spec files
        for page_file in PAGES_DIR.glob("*.ts"):
            if page_file.name in failure.stack_trace or page_file.stem in failure.stack_trace:
                target_file = page_file
                break

        if not target_file and failure.file_path:
            full_path = AUTOMATION_DIR / failure.file_path
            if full_path.exists():
                target_file = full_path

        if target_file and target_file.exists():
            code_context = target_file.read_text(encoding="utf-8")

        system_prompt = (
            "Você é o Agente Analista Especialista em QA e Testes E2E com Playwright.\n"
            "Sua missão é inspecionar o erro do teste, entender a causa raiz da quebra\n"
            "(por exemplo: seletor de locator obsoleto/alterado no DOM, timeout de renderização,\n"
            "mudança de texto de botão ou violação de visibilidade).\n"
            "Responda em formato estruturado com:\n"
            "1. Causa Raiz\n"
            "2. Arquivo Alvo afetado (Page Object ou Spec)\n"
            "3. Seletor ou Asserção que falhou\n"
            "4. Recomendação de correção para o Agente Desenvolvedor."
        )

        user_prompt = (
            f"Título do Teste: {failure.title}\n"
            f"Mensagem de Erro: {failure.error_message}\n"
            f"Stack Trace:\n{failure.stack_trace}\n\n"
            f"Arquivo Alvo Identificado: {target_file}\n"
            f"Código do Arquivo Alvo:\n```typescript\n{code_context}\n```"
        )

        analysis = self.generate(system_prompt, user_prompt)

        return {
            "status": "success",
            "target_file": str(target_file) if target_file else None,
            "target_code": code_context,
            "analysis": analysis,
            "failure_summary": failure.error_message[:200]
        }
