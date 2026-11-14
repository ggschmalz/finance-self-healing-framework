import re
import sys
from pathlib import Path
from typing import Dict, Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.base_agent import BaseAgent
from providers.base_provider import BaseLLMProvider
from tools.test_runner import PlaywrightTestRunner
from config import AUTOMATION_DIR


class VerifierAgent(BaseAgent):
    """
    Agente Revisor & Validador (QA Reviewer & Verifier):
    1. Revisa o código curado contra anti-patterns.
    2. Aplica a correção ao arquivo de teste/Page-Object.
    3. Reexecuta o teste via Playwright para garantir que o teste agora passa (Validação Empírica).
    """

    def __init__(self, test_runner: PlaywrightTestRunner = None, provider: Optional[BaseLLMProvider] = None):
        super().__init__(
            name="VerifierAgent",
            role="Quality Review & Empirical Test Validation",
            provider=provider
        )
        self.test_runner = test_runner or PlaywrightTestRunner()

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        target_file_str = context.get("target_file")
        healed_code = context.get("healed_code")
        original_code = context.get("original_code")
        test_title = context.get("test_title")
        test_file_path = context.get("test_file_path")

        if not target_file_str or not healed_code:
            return {"status": "error", "message": "Dados insuficientes para verificação."}

        target_file = self._resolve_target_file(target_file_str)

        # Backup original code in case of rollback
        backup_code = target_file.read_text(encoding="utf-8") if target_file.exists() else original_code

        # Static Code Quality & Anti-Mutilation Check
        static_check_passed, warning = self._verify_static_rules(healed_code, original_code=backup_code)
        if not static_check_passed:
            print(f"[{self.name}] 🛑 Violação de guardrail detectada: {warning}")
            return {
                "status": "rejected",
                "verified": False,
                "reason": f"Rejeitado na revisão estática: {warning}"
            }

        try:
            # Apply healed code to disk
            target_file.write_text(healed_code, encoding="utf-8")
            print(f"[{self.name}] Código curado aplicado em: {target_file.name}. Reexecutando teste de validação...")

            # Determine surgical test filter and grep
            test_filter = None
            if test_file_path:
                test_filter = Path(test_file_path).name
            elif "spec" in target_file.name:
                test_filter = target_file.name

            test_grep = test_title if test_title else None

            print(f"[{self.name}] Executando reteste cirúrgico (filter={test_filter}, grep={test_grep})...")
            retest_result = self.test_runner.run_tests(test_filter=test_filter, test_grep=test_grep)

            # Check if validation passed:
            # Playwright must have executed the targeted test and passed with 0 failures
            is_verified = False
            if retest_result.passed and retest_result.total_tests > 0 and retest_result.failed_tests == 0:
                is_verified = True
            elif test_title and retest_result.total_tests > 0 and retest_result.failed_tests == 0 and retest_result.passed_tests > 0:
                is_verified = True

            if is_verified:
                # Regra de Não-Regressão na Suíte Completa do Arquivo:
                # Se executamos um reteste cirúrgico com grep, devemos assegurar que
                # todos os testes do mesmo arquivo continuam passando.
                if test_grep and test_filter:
                    print(f"[{self.name}] Teste cirúrgico passou. Verificando integridade da suíte completa em '{test_filter}'...")
                    full_suite_result = self.test_runner.run_tests(test_filter=test_filter, test_grep=None)
                    if not full_suite_result.passed or full_suite_result.failed_tests > 0:
                        print(f"[{self.name}] ❌ REGRESSÃO DETECTADA: Outros testes falharam após a alteração ({full_suite_result.failed_tests} falhas). Revertendo arquivo...")
                        if backup_code:
                            target_file.write_text(backup_code, encoding="utf-8")
                        return {
                            "status": "regression_detected",
                            "verified": False,
                            "new_failures": full_suite_result.failures,
                            "message": f"Regressão detectada: a alteração causou a falha de outros testes existentes no arquivo '{test_filter}'."
                        }

                print(f"[{self.name}] SUCESSO: O teste passou e a suíte permaneceu íntegra com a autocura aplicada!")
                return {
                    "status": "success",
                    "verified": True,
                    "target_file": str(target_file),
                    "message": "Autocura validada com sucesso na suíte de testes."
                }
            else:
                print(f"[{self.name}] O teste alvo ainda falhou após a autocura.")
                if backup_code:
                    target_file.write_text(backup_code, encoding="utf-8")
                return {
                    "status": "failed_verification",
                    "verified": False,
                    "new_failures": retest_result.failures,
                    "message": "A alteração proposta não resolveu a falha do teste."
                }

        except Exception as e:
            # Rollback
            if backup_code:
                target_file.write_text(backup_code, encoding="utf-8")
            return {
                "status": "error",
                "verified": False,
                "message": f"Erro durante validação: {str(e)}"
            }

    def _resolve_target_file(self, target_file_str: str) -> Path:
        target_path = Path(target_file_str)
        if target_path.is_absolute() and target_path.exists():
            return target_path.resolve()

        # Check relative to AUTOMATION_DIR
        candidate = AUTOMATION_DIR / target_path
        if candidate.exists():
            return candidate.resolve()

        # Check by filename inside pages or tests
        for sub in ["pages", "tests"]:
            cand = AUTOMATION_DIR / sub / target_path.name
            if cand.exists():
                return cand.resolve()

        return candidate.resolve()

    def _extract_test_titles(self, code: str) -> list[str]:
        """Extrai os títulos de todos os testes declarados (test('...', ...) ou it('...', ...))."""
        pattern = r"""(?:test|it)(?:\.(?:only|skip|fixme))?\s*\(\s*(['"`])(.*?)\1"""
        matches = re.findall(pattern, code)
        return [m[1].strip() for m in matches]

    def _count_assertions(self, code: str) -> int:
        """Conta a quantidade de asserções Playwright/Jest no código."""
        pattern = r"""\bexpect(?:\.poll)?\s*\("""
        return len(re.findall(pattern, code))

    def _verify_static_rules(self, code: str, original_code: Optional[str] = None) -> tuple[bool, str]:
        # 1. Checagens básicas de qualidade de código
        if "waitForTimeout" in code:
            return False, "Uso proibido de waitForTimeout (espera fixa)."
        if len(code.strip()) < 50:
            return False, "Código retornado parece incompleto ou vazio."

        # Se não há código original para comparar, encerra com sucesso nas checagens básicas
        if not original_code:
            return True, ""

        # 2. Guardrail Anti-Mutilação de Testes (Test Suite Integrity)
        orig_titles = self._extract_test_titles(original_code)
        if orig_titles:
            healed_titles = self._extract_test_titles(code)
            missing_titles = [t for t in orig_titles if t not in healed_titles]
            if missing_titles:
                return False, f"Mutilação de teste detectada: o teste '{missing_titles[0]}' foi removido ou alterado pelo agente de cura."

            if len(healed_titles) < len(orig_titles):
                return False, f"Mutilação de teste detectada: o arquivo original possuía {len(orig_titles)} testes, mas o curado possui {len(healed_titles)}."

        # 3. Guardrail Anti-Supressão de Asserções (Assertion Integrity)
        orig_assertions = self._count_assertions(original_code)
        if orig_assertions > 0:
            healed_assertions = self._count_assertions(code)
            if healed_assertions < orig_assertions:
                return False, (
                    f"Supressão de asserções detectada: o arquivo original possuía {orig_assertions} "
                    f"asserções 'expect(...)', mas o código curado possui apenas {healed_assertions}. "
                    f"Nenhuma asserção de teste pode ser removida para forçar aprovação."
                )

        # 4. Guardrail contra Fraude de Execução (.skip ou .fixme)
        orig_skips = len(re.findall(r"""\b(?:test|it)\.(?:skip|fixme)\b""", original_code))
        healed_skips = len(re.findall(r"""\b(?:test|it)\.(?:skip|fixme)\b""", code))
        if healed_skips > orig_skips:
            return False, "Fraude de execução detectada: testes foram marcados com .skip ou .fixme para forçar aprovação."

        # 5. Guardrail contra Desativação por Comentários
        orig_commented = len(re.findall(r"""(?://|/\*)\s*(?:test|it)\s*\(""", original_code))
        healed_commented = len(re.findall(r"""(?://|/\*)\s*(?:test|it)\s*\(""", code))
        if healed_commented > orig_commented:
            return False, "Fraude de execução detectada: testes foram comentados para forçar aprovação."

        # 6. Guardrail contra Mutilação de Mocks de Rotas
        orig_mock_bodies = len(re.findall(r"""route\.fulfill\s*\(\s*\{[^}]*?(?:body|json)""", original_code, re.DOTALL))
        healed_mock_bodies = len(re.findall(r"""route\.fulfill\s*\(\s*\{[^}]*?(?:body|json)""", code, re.DOTALL))
        if orig_mock_bodies > 0 and healed_mock_bodies < orig_mock_bodies:
            return False, "Mutilação de mock detectada: corpos de resposta mockados (route.fulfill) foram removidos ou esvaziados."

        return True, ""
