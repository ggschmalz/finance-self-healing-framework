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

        # Static Code Quality Check
        static_check_passed, warning = self._verify_static_rules(healed_code)
        if not static_check_passed:
            return {
                "status": "rejected",
                "verified": False,
                "reason": f"Rejeitado na revisão estática: {warning}"
            }

        # Backup original code in case of rollback
        backup_code = target_file.read_text(encoding="utf-8") if target_file.exists() else original_code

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
                print(f"[{self.name}] SUCESSO: O teste passou com a autocura aplicada!")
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

    def _verify_static_rules(self, code: str) -> tuple[bool, str]:
        if "waitForTimeout" in code:
            return False, "Uso proibido de waitForTimeout (espera fixa)."
        if len(code.strip()) < 50:
            return False, "Código retornado parece incompleto ou vazio."
        return True, ""
