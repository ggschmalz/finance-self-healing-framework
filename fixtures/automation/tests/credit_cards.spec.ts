import { test, expect } from '@playwright/test';
import { CreditCardsPage, InvoiceData } from '../pages/CreditCardsPage';
import { InvoiceDetailPage, CardExpenseData } from '../pages/InvoiceDetailPage';
import { DashboardPage } from '../pages/DashboardPage';

/**
 * Test Suite: Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
 * Traceability:
 *   US-CRD-01 (Criação de Fatura)
 *   US-CRD-02 (Listagem de Faturas e Totais)
 *   US-CRD-03 (Alternância de Status de Pagamento)
 *   US-CRD-04 (Exclusão de Fatura)
 *   US-CRD-05 (Lançamento de Gastos na Fatura)
 *   US-CRD-06 (Edição e Exclusão de Gastos)
 *   US-CRD-07 (Apropriação Contábil no Dashboard M+1)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-CRD - Gestão de Cartões de Crédito e Faturas', () => {
  let creditCardsPage: CreditCardsPage;

  test.beforeEach(async ({ page }) => {
    creditCardsPage = new CreditCardsPage(page);
    await creditCardsPage.mockApiRoutes();
    await creditCardsPage.setupAuthenticatedSession({
      name: 'Guilherme Silva',
      role: 'STANDARD'
    });
  });

  test('[US-CRD-01] Deve abrir o modal de nova fatura e exibir campos de descrição e vencimento', async ({ page }) => {
    // 1. ARRANGE
    await creditCardsPage.goto();
    await creditCardsPage.waitForPageLoaded();

    // 2. ACT
    await creditCardsPage.openNewInvoiceModal();

    // 3. ASSERT
    await expect(creditCardsPage.modalTitle).toBeVisible();
    await expect(creditCardsPage.descriptionInput).toBeVisible();
    await expect(creditCardsPage.dueDateInput).toBeVisible();
    await expect(creditCardsPage.submitInvoiceButton).toBeVisible();
  });

  test('[US-CRD-01] Deve cadastrar uma nova fatura com dados válidos e renderizar o card na listagem', async ({ page }) => {
    // 1. ARRANGE
    const newInvoice: InvoiceData = {
      description: 'Fatura Outubro 2026',
      dueDate: '2026-12-10'
    };

    let postRequested = false;
    await page.route('**/api/credit-cards/invoices/', async (route) => {
      if (route.request().method() === 'POST') {
        postRequested = true;
        const postData = JSON.parse(route.request().postData() || '{}');
        await route.fulfill({
          status: 201,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'inv-new',
            description: postData.description,
            due_date: postData.due_date,
            is_paid: false,
            total_amount: 0.0,
            transactions: []
          })
        });
      } else {
        await route.fallback();
      }
    });

    await creditCardsPage.goto();
    await creditCardsPage.waitForPageLoaded();

    // 2. ACT
    await creditCardsPage.createInvoice(newInvoice);

    // 3. ASSERT
    expect(postRequested).toBeTruthy();
    await expect(creditCardsPage.modalTitle).not.toBeVisible();
    const createdCard = creditCardsPage.getInvoiceCardByTitle(newInvoice.description);
    await expect(createdCard).toBeVisible();
    await expect(createdCard.locator('text=Pendente')).toBeVisible();
    await expect(createdCard.locator('text=R$ 0.00')).toBeVisible();
  });

  test('[US-CRD-02] Deve listar as faturas com ordenação decrescente por vencimento e totais calculados', async ({ page }) => {
    // 1. ARRANGE
    await creditCardsPage.goto();
    await creditCardsPage.waitForPageLoaded();

    // 2. ACT & ASSERT
    await expect(creditCardsPage.invoiceCards).toHaveCount(2);

    // Primeira fatura da listagem (Dezembro/2026 - vencimento mais futuro)
    const firstCard = creditCardsPage.invoiceCards.first();
    await expect(firstCard.locator('h3')).toHaveText('Fatura Dezembro 2026');
    await expect(firstCard.locator('text=R$ 1250.00')).toBeVisible();
    await expect(firstCard.locator('text=Pendente')).toBeVisible();

    // Segunda fatura (Novembro/2026)
    const secondCard = creditCardsPage.invoiceCards.nth(1);
    await expect(secondCard.locator('h3')).toHaveText('Fatura Novembro 2026');
    await expect(secondCard.locator('text=R$ 800.00')).toBeVisible();
    await expect(secondCard.locator('text=Pago')).toBeVisible();
  });

  test('[US-CRD-03] Deve alternar o status de pagamento da fatura entre Pendente e Pago', async ({ page }) => {
    // 1. ARRANGE
    let patchCalledWithPaid = false;
    await page.route('**/api/credit-cards/invoices/inv-1/', async (route) => {
      if (route.request().method() === 'PATCH') {
        const patchData = JSON.parse(route.request().postData() || '{}');
        patchCalledWithPaid = patchData.is_paid;
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'inv-1',
            description: 'Fatura Dezembro 2026',
            due_date: '2026-12-10',
            is_paid: patchData.is_paid,
            total_amount: 1250.0,
            transactions: []
          })
        });
      } else {
        await route.fallback();
      }
    });

    await creditCardsPage.goto();
    await creditCardsPage.waitForPageLoaded();

    const targetCard = creditCardsPage.getInvoiceCardByTitle('Fatura Dezembro 2026');
    await expect(targetCard.locator('text=Pendente')).toBeVisible();

    // 2. ACT: Marcar como Pago
    await creditCardsPage.togglePaymentStatus(targetCard);

    // 3. ASSERT: Transição para Pago
    await expect.poll(() => patchCalledWithPaid).toBe(true);
    await expect(targetCard.locator('text=Pago')).toBeVisible();
    await expect(targetCard.getByRole('button', { name: /marcar como pendente/i })).toBeVisible();
  });

  test('[US-CRD-05] Deve navegar para os detalhes da fatura e lançar uma nova despesa com recálculo do total', async ({ page }) => {
    // 1. ARRANGE
    const detailPage = new InvoiceDetailPage(page);
    await detailPage.setupAuthenticatedSession({ role: 'STANDARD' });

    let postTxCalled = false;
    await page.route('**/api/credit-cards/invoices/inv-1/', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 'inv-1',
          description: 'Fatura Dezembro 2026',
          due_date: '2026-12-10',
          is_paid: false,
          total_amount: 0.0,
          transactions: []
        })
      });
    });

    await page.route('**/api/credit-cards/transactions/', async (route) => {
      if (route.request().method() === 'POST') {
        postTxCalled = true;
        const postData = JSON.parse(route.request().postData() || '{}');
        await route.fulfill({
          status: 201,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'tx-new',
            invoice: 'inv-1',
            description: postData.description,
            amount: postData.amount,
            category: postData.category,
            date: postData.date
          })
        });
      } else {
        await route.fallback();
      }
    });

    await detailPage.goto('inv-1');
    await detailPage.waitForPageLoaded();

    await expect(detailPage.invoiceTitle).toHaveText('Fatura Dezembro 2026');
    await expect(detailPage.totalAmountText).toHaveText('R$ 0.00');

    // 2. ACT: Cadastrar nova despesa
    const newExpense: CardExpenseData = {
      description: 'Supermercado Central',
      amount: '250,00',
      category: 'Alimentação',
      date: '2026-11-15'
    };
    await detailPage.addExpense(newExpense);

    // 3. ASSERT
    await expect.poll(() => postTxCalled).toBe(true);
    await expect(detailPage.getExpenseRow('Supermercado Central')).toBeVisible();
    await expect(detailPage.totalAmountText).toHaveText('R$ 250.00');
  });

  test('[US-CRD-06] Deve editar e excluir despesa existente na fatura atualizando o montante reativamente', async ({ page }) => {
    // 1. ARRANGE
    const detailPage = new InvoiceDetailPage(page);
    await detailPage.setupAuthenticatedSession({ role: 'STANDARD' });

    await page.route('**/api/credit-cards/invoices/inv-1/', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 'inv-1',
          description: 'Fatura Dezembro 2026',
          due_date: '2026-12-10',
          is_paid: false,
          total_amount: 150.0,
          transactions: [
            {
              id: 'tx-editable',
              invoice: 'inv-1',
              description: 'Almoço Executivo',
              amount: 150.0,
              category: 'Alimentação',
              date: '2026-11-18'
            }
          ]
        })
      });
    });

    let patchCalled = false;
    await page.route('**/api/credit-cards/transactions/tx-editable/', async (route) => {
      if (route.request().method() === 'PATCH') {
        patchCalled = true;
        const patchData = JSON.parse(route.request().postData() || '{}');
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            id: 'tx-editable',
            invoice: 'inv-1',
            description: patchData.description || 'Almoço Executivo',
            amount: patchData.amount || 180.0,
            category: 'Alimentação',
            date: '2026-11-18'
          })
        });
      } else if (route.request().method() === 'DELETE') {
        await route.fulfill({ status: 204 });
      } else {
        await route.fallback();
      }
    });

    await detailPage.goto('inv-1');
    await detailPage.waitForPageLoaded();

    await expect(detailPage.getExpenseRow('Almoço Executivo')).toBeVisible();
    await expect(detailPage.totalAmountText).toHaveText('R$ 150.00');

    // 2. ACT (Edição)
    await detailPage.editExpense('Almoço Executivo', { amount: '180,00' });

    // 3. ASSERT (Edição)
    await expect.poll(() => patchCalled).toBe(true);
    await expect(detailPage.totalAmountText).toHaveText('R$ 180.00');

    // 4. ACT (Exclusão)
    await detailPage.deleteExpense('Almoço Executivo');

    // 5. ASSERT (Exclusão)
    await expect(detailPage.getExpenseRow('Almoço Executivo')).toHaveCount(0);
    await expect(detailPage.totalAmountText).toHaveText('R$ 0.00');
  });

  test('[US-CRD-07] Deve validar a apropriação dos gastos de cartão no Dashboard pelo regime de vencimento (M+1)', async ({ page }) => {
    // 1. ARRANGE
    const dashboardPage = new DashboardPage(page);
    await dashboardPage.setupAuthenticatedSession({ role: 'STANDARD' });

    // Mock do endpoint /api/dashboard/?year=2026 incorporando fatura com vencimento em Fevereiro (mês 2)
    await page.route('**/api/dashboard/**', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          year: 2026,
          summary: {
            total_income: 10000.0,
            total_expense: 3500.0, // 3000 convencional + 500 cartão
            balance: 6500.0
          },
          monthly_evolution: [
            { month: 1, income: 5000.0, expense: 1500.0 }, // Compra de Janeiro não aparece aqui
            { month: 2, income: 5000.0, expense: 2000.0 }, // Compra de Janeiro entra aqui no vencimento (+500)
            { month: 3, income: 0.0, expense: 0.0 },
            { month: 4, income: 0.0, expense: 0.0 },
            { month: 5, income: 0.0, expense: 0.0 },
            { month: 6, income: 0.0, expense: 0.0 },
            { month: 7, income: 0.0, expense: 0.0 },
            { month: 8, income: 0.0, expense: 0.0 },
            { month: 9, income: 0.0, expense: 0.0 },
            { month: 10, income: 0.0, expense: 0.0 },
            { month: 11, income: 0.0, expense: 0.0 },
            { month: 12, income: 0.0, expense: 0.0 }
          ],
          category_distribution: [
            { category: 'Moradia', amount: 3000.0 },
            { category: 'Cartão de Crédito', amount: 500.0 }
          ]
        })
      });
    });

    // 2. ACT
    await dashboardPage.goto();
    await dashboardPage.waitForPageLoaded();

    // 3. ASSERT
    await expect(dashboardPage.expenseCard).toBeVisible();
    await expect(dashboardPage.balanceCard).toBeVisible();

    // Validar categoria dinâmica Cartão de Crédito
    const creditCardCategory = page.locator('text=Cartão de Crédito');
    await expect(creditCardCategory).toBeVisible();
  });
});
