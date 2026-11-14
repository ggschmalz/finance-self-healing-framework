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

        previous_attempt_error = context.get("previous_attempt_error")

        # Fallback: if target_code is missing but target_file is provided, read from disk
        if target_file and not target_code:
            from config import AUTOMATION_DIR, FRAMEWORK_DIR
            p = Path(target_file)
            if not p.is_absolute():
                p = AUTOMATION_DIR / p
            if p.exists():
                try:
                    target_code = p.read_text(encoding="utf-8")
                except Exception:
                    pass
            if not target_code:
                # Fallback para fixtures/automation embutidas no framework
                fixture_cands = [
                    FRAMEWORK_DIR / "fixtures" / "automation" / "pages" / p.name,
                    FRAMEWORK_DIR / "fixtures" / "automation" / "tests" / p.name,
                    FRAMEWORK_DIR / "fixtures" / "automation" / p.name
                ]
                for cand in fixture_cands:
                    if cand.exists():
                        try:
                            target_code = cand.read_text(encoding="utf-8")
                            break
                        except Exception:
                            pass

        if not target_file:
            return {"status": "error", "message": "Arquivo alvo não especificado."}

        if not target_code:
            broken_loc = context.get("broken_locator_or_assertion", "")
            target_code = f"// Stub sintático para {Path(target_file).name}\n{broken_loc}\n"

        system_prompt = (
            "Você é o Agente Desenvolvedor de Autocura (Self-Healing Coder).\n"
            "Sua responsabilidade é reescrever o arquivo de teste ou Page-Object corrigindo a falha diagnosticada.\n\n"
            "DIRETRIZES FUNDAMENTAIS E REGRAS INVIOLÁVEIS:\n"
            "1. PROIBIÇÃO ABSOLUTA DE MUTILAÇÃO DE TESTES: Você NUNCA deve remover, excluir, omitir ou comentar blocos de teste (test(...), it(...), describe(...)). Todos os testes existentes no arquivo original DEVEM ser preservados integralmente.\n"
            "2. PROIBIÇÃO ABSOLUTA DE SUPRESSÃO DE ASSERÇÕES: Você NUNCA deve remover, enfraquecer, comentar ou esvaziar asserções (expect(...)). As asserções representam os oráculos de teste das regras de negócio. Nenhuma asserção pode ser excluída para forçar um status de sucesso. A autocura deve atuar exclusivamente na robustez dos seletores/localizadores e sincronização assíncrona inteligente (expect.poll, waitFor).\n"
            "3. PROIBIÇÃO DE ALTERAR OU MUTILAR MOCKS DE API: Nunca esvazie ou remova corpos de resposta de rotas mockadas (route.fulfill({ body: ... })) para contornar erros de renderização ou mascarar falhas.\n"
            "4. Priorize localizadores semânticos e resilientes do Playwright (getByRole, getByLabel, getByText com regex case-insensitive).\n"
            "5. Mantenha o padrão arquitetural Page Object Model e AAA (Arrange, Act, Assert).\n"
            "6. NÃO utilize sleeps rígidos (como page.waitForTimeout).\n"
            "7. Retorne APENAS o código TypeScript completo e corrigido do arquivo, envolvido estritamente em um bloco de código markdown ```typescript ... ```."
        )

        user_prompt = (
            f"Relatório de Diagnóstico do Analista:\n{analysis}\n\n"
        )
        if previous_attempt_error:
            user_prompt += (
                f"🚨 ATENÇÃO - A TENTATIVA ANTERIOR FOI REJEITADA PELO VERIFICADOR:\n"
                f"{previous_attempt_error}\n"
                f"Ajuste sua correção para solucionar o erro acima SEM VIOLAR as regras (nunca remova testes ou asserções!).\n\n"
            )
        user_prompt += (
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
