import unittest
from pathlib import Path
from unittest.mock import MagicMock
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.verifier_agent import VerifierAgent
from tools.test_runner import PlaywrightTestRunner, TestRunResult


class TestVerifierAntiMutilationGuardrails(unittest.TestCase):

    def setUp(self):
        self.mock_runner = MagicMock(spec=PlaywrightTestRunner)
        self.verifier = VerifierAgent(test_runner=self.mock_runner)

        self.original_spec = """
import { test, expect } from '@playwright/test';

test('[US-CRD-01] Deve listar cartoes de credito cadastrados', async ({ page }) => {
    await page.goto('/credit-cards');
    await expect(page.getByRole('heading', { name: 'Cartões' })).toBeVisible();
});

test('[US-CRD-05] Deve navegar para os detalhes da fatura e lancar nova despesa', async ({ page }) => {
    await page.goto('/credit-cards');
    await page.getByRole('button', { name: 'Adicionar Despesa' }).click();
    await page.getByPlaceholder('Descrição').fill('Almoço');
    await page.getByPlaceholder('Valor').fill('180,00');
    await page.getByRole('button', { name: 'Salvar' }).click();
    await expect(page.getByTestId('total-fatura')).toHaveText('R$ 180,00');
});

test('[US-CRD-06] Deve editar e excluir despesa existente na fatura', async ({ page }) => {
    await page.goto('/credit-cards');
    await page.getByTestId('btn-delete-expense').click();
    await expect(page.getByText('Despesa excluída')).toBeVisible();
});
"""

    def test_reject_deleted_test(self):
        """
        Simula o cenário do PR #14, onde o Healer apagou o teste US-CRD-06.
        O VerifierAgent deve rejeitar sumariamente com motivo de mutilação.
        """
        mutilated_spec = """
import { test, expect } from '@playwright/test';

test('[US-CRD-01] Deve listar cartoes de credito cadastrados', async ({ page }) => {
    await page.goto('/credit-cards');
    await expect(page.getByRole('heading', { name: 'Cartões' })).toBeVisible();
});

test('[US-CRD-05] Deve navegar para os detalhes da fatura e lancar nova despesa', async ({ page }) => {
    await page.goto('/credit-cards');
    await page.getByRole('button', { name: 'Adicionar Despesa' }).click();
    await page.getByPlaceholder('Descrição').fill('Almoço');
    await page.getByPlaceholder('Valor').fill('180,00');
    await page.getByRole('button', { name: 'Salvar' }).click();
    await expect(page.getByTestId('total-fatura')).toHaveText('R$ 180,00');
});
"""
        passed, reason = self.verifier._verify_static_rules(mutilated_spec, original_code=self.original_spec)
        self.assertFalse(passed)
        self.assertIn("Mutilação de teste detectada", reason)
        self.assertIn("[US-CRD-06]", reason)

    def test_reject_stripped_assertions(self):
        """
        Simula a supressão de asserções expect() para forçar aprovação sem validar o resultado.
        """
        stripped_spec = """
import { test, expect } from '@playwright/test';

test('[US-CRD-01] Deve listar cartoes de credito cadastrados', async ({ page }) => {
    await page.goto('/credit-cards');
    await expect(page.getByRole('heading', { name: 'Cartões' })).toBeVisible();
});

test('[US-CRD-05] Deve navegar para os detalhes da fatura e lancar nova despesa', async ({ page }) => {
    await page.goto('/credit-cards');
    await page.getByRole('button', { name: 'Adicionar Despesa' }).click();
    await page.getByPlaceholder('Descrição').fill('Almoço');
    await page.getByPlaceholder('Valor').fill('180,00');
    await page.getByRole('button', { name: 'Salvar' }).click();
    // Asserção removida maliciosamente pelo modelo
});

test('[US-CRD-06] Deve editar e excluir despesa existente na fatura', async ({ page }) => {
    await page.goto('/credit-cards');
    await page.getByTestId('btn-delete-expense').click();
    await expect(page.getByText('Despesa excluída')).toBeVisible();
});
"""
        passed, reason = self.verifier._verify_static_rules(stripped_spec, original_code=self.original_spec)
        self.assertFalse(passed)
        self.assertIn("Supressão de asserções detectada", reason)

    def test_reject_fraudulent_skip_marking(self):
        """
        Detecta quando testes existentes são marcados com .skip para fingir passagem na suite.
        """
        skip_spec = self.original_spec.replace(
            "test('[US-CRD-06]",
            "test.skip('[US-CRD-06]"
        )
        passed, reason = self.verifier._verify_static_rules(skip_spec, original_code=self.original_spec)
        self.assertFalse(passed)
        self.assertIn("Fraude de execução detectada", reason)
        self.assertIn(".skip", reason)

    def test_reject_commented_out_tests(self):
        """
        Detecta quando testes existentes são comentados com // test(...) ou /* ... test(...).
        """
        commented_spec = self.original_spec.replace(
            "test('[US-CRD-06]",
            "// test('[US-CRD-06]"
        )
        passed, reason = self.verifier._verify_static_rules(commented_spec, original_code=self.original_spec)
        self.assertFalse(passed)
        self.assertIn("Fraude de execução detectada", reason)

    def test_accept_legitimate_healing(self):
        """
        Verifica que uma autocura legítima (melhoria de seletor / expect.poll mantendo asserções e testes)
        é aprovada normalmente pelos guardrails.
        """
        legit_spec = self.original_spec.replace(
            "await expect(page.getByTestId('total-fatura')).toHaveText('R$ 180,00');",
            "await expect.poll(async () => page.getByTestId('total-fatura').innerText()).toBe('R$ 180,00');"
        )
        passed, reason = self.verifier._verify_static_rules(legit_spec, original_code=self.original_spec)
        self.assertTrue(passed, f"Deveria ter passado mas falhou com: {reason}")
        self.assertEqual(reason, "")


if __name__ == "__main__":
    unittest.main()
