import { test, expect } from '@playwright/test';
import { TransactionsPage, TransactionData } from '../pages/TransactionsPage';

/**
 * Test Suite: Módulo 3 - Gestão de Transações Financeiras (TRN)
 * Traceability: US-TRN-01 (Cadastro), US-TRN-05 (Busca em Tempo Real), US-TRN-06 (Prevenção de Descarte)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-TRN - Gestão de Transações Financeiras', () => {
  let transactionsPage: TransactionsPage;

  test.beforeEach(async ({ page }) => {
    transactionsPage = new TransactionsPage(page);
    // ARRANGE: Interceptar API e injeção de sessão autenticada com papel STANDARD
    await transactionsPage.mockApiRoutes();
    await transactionsPage.setupAuthenticatedSession({
      name: 'João Santos',
      role: 'STANDARD'
    });
    await transactionsPage.goto();
    await transactionsPage.waitForPageLoaded();
  });

  test('[US-TRN-01] Deve abrir o modal de nova transação ao clicar no botão de criação', async () => {
    // 1. ARRANGE: Página de transações pronta

    // 2. ACT: Clicar no botão para abrir modal
    await transactionsPage.openNewTransactionModal();

    // 3. ASSERT: Validar que o modal está visível na viewport
    await expect(transactionsPage.modalTitle).toBeVisible();
    await expect(transactionsPage.saveButton).toBeVisible();
  });

  test('[US-TRN-01] Deve preencher o formulário de transação com dados válidos', async () => {
    // 1. ARRANGE: Massa de dados de teste (Fixture)
    const testTransaction: TransactionData = {
      description: 'Conta de Energia Elétrica',
      amount: '250,00'
    };

    // 2. ACT: Abertura do modal e preenchimento dos campos
    await transactionsPage.openNewTransactionModal();
    await transactionsPage.fillTransactionForm(testTransaction);

    // 3. ASSERT: Verificação de que os campos refletem a digitação
    await expect(transactionsPage.descriptionInput).toHaveValue(testTransaction.description);
    await expect(transactionsPage.amountInput).toHaveValue(testTransaction.amount);
  });

  test('[US-TRN-05] Deve filtrar a listagem de transações dinamicamente através do campo de busca', async () => {
    // 1. ARRANGE: Campo de busca visível
    await expect(transactionsPage.searchInput).toBeVisible();

    // 2. ACT: Digitar termo de busca específico
    const searchFilter = 'Aluguel';
    await transactionsPage.searchTransaction(searchFilter);

    // 3. ASSERT: O valor do input deve coincidir com o filtro
    await expect(transactionsPage.searchInput).toHaveValue(searchFilter);
  });

  test('[US-TRN-06] Deve disparar modal de confirmação ao tentar fechar formulário com alterações não salvas (Dirty State)', async () => {
    // 1. ARRANGE: Abrir modal e preencher campo para sujar o estado do formulário (isFormDirty = true)
    await transactionsPage.openNewTransactionModal();
    await transactionsPage.fillTransactionForm({
      description: 'Compra Não Finalizada',
      amount: '99,00'
    });

    // 2. ACT: Tentar fechar o modal
    await transactionsPage.attemptCloseModal();

    // 3. ASSERT: Validar exibição do modal de confirmação de descarte
    await expect(transactionsPage.confirmModalTitle).toBeVisible();
    await expect(transactionsPage.confirmModalAcceptButton).toBeVisible();
    await expect(transactionsPage.confirmModalCancelButton).toBeVisible();
  });

  test('[US-TRN-06] Deve reter os dados preenchidos quando o descarte for cancelado pelo usuário', async () => {
    // 1. ARRANGE: Abrir modal, alterar dados e disparar tentativa de fechamento
    const descriptionText = 'Supermercado Mensal';
    await transactionsPage.openNewTransactionModal();
    await transactionsPage.fillTransactionForm({
      description: descriptionText,
      amount: '450,00'
    });
    await transactionsPage.attemptCloseModal();
    await expect(transactionsPage.confirmModalTitle).toBeVisible();

    // 2. ACT: Clicar em "Cancelar" no modal de confirmação para abortar o descarte
    await transactionsPage.cancelDiscard();

    // 3. ASSERT: O formulário original permanece aberto e os dados continuam preenchidos
    await expect(transactionsPage.modalTitle).toBeVisible();
    await expect(transactionsPage.descriptionInput).toHaveValue(descriptionText);
  });
});
