import { test, expect } from '@playwright/test';
import { DashboardPage } from '../pages/DashboardPage';

/**
 * Test Suite: Módulo 4 - Análise Consolidada e Inteligência Financeira - Dashboard (DSH)
 * Traceability: US-DSH-01 (Consolidação Anual), US-DSH-03 (Monitoramento Cambial)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-DSH - Dashboard Financeiro e Indicadores', () => {
  let dashboardPage: DashboardPage;

  test.beforeEach(async ({ page }) => {
    dashboardPage = new DashboardPage(page);
    // ARRANGE: Interceptar chamadas de API e simular sessão autenticada
    await dashboardPage.mockApiRoutes();
    await dashboardPage.setupAuthenticatedSession();
    await dashboardPage.goto();
    await dashboardPage.waitForPageLoaded();
  });

  test('[US-DSH-01 - Cenário 1] Deve renderizar os 3 cartões de indicadores anuais (Receitas, Despesas e Total Líquido)', async () => {
    // 1. ARRANGE & ACT: Carregamento do painel
    await expect(dashboardPage.pageHeading).toBeVisible();

    // 2. ASSERT: Validação de visibilidade dos indicadores
    await expect(dashboardPage.incomeCard).toBeVisible();
    await expect(dashboardPage.expenseCard).toBeVisible();
    await expect(dashboardPage.balanceCard).toBeVisible();
  });

  test('[US-DSH-01 - Cenário 2] Deve garantir a integridade contábil do balanço anual (Total Líquido = Receitas - Despesas)', async () => {
    // 1. ARRANGE: Capturar os textos formatados dos cards
    const incomeStr = await dashboardPage.getIncomeText();
    const expenseStr = await dashboardPage.getExpenseText();
    const balanceStr = await dashboardPage.getBalanceText();

    // 2. ACT: Converter os valores em números decimais
    const incomeVal = await dashboardPage.parseCurrencyValue(incomeStr);
    const expenseVal = await dashboardPage.parseCurrencyValue(expenseStr);
    const balanceVal = await dashboardPage.parseCurrencyValue(balanceStr);

    // 3. ASSERT: Validar a equação contábil fundamental com tolerância de centavos
    const calculatedBalance = incomeVal - expenseVal;
    expect(Math.abs(balanceVal - calculatedBalance)).toBeLessThanOrEqual(0.05);
  });

  test('[US-DSH-01 - Cenário 3] Deve permitir alternância do ano de análise pelo seletor de anos', async () => {
    // 1. ARRANGE: Verificar se o select de ano está disponível
    await expect(dashboardPage.yearSelect).toBeVisible();

    // 2. ACT: Selecionar um ano específico
    const currentYear = new Date().getFullYear().toString();
    await dashboardPage.selectYear(currentYear);

    // 3. ASSERT: Validar que o valor do select foi atualizado
    await expect(dashboardPage.yearSelect).toHaveValue(currentYear);
  });

  test('[US-DSH-03] Deve exibir cotações cambiais em tempo real para Dólar Americano e Euro', async () => {
    // 1. ARRANGE & ACT: Painel de cotações carregado na viewport

    // 2. ASSERT: Validar renderização dos cards de moedas estrangeiras
    await expect(dashboardPage.dollarRateCard).toBeVisible();
    await expect(dashboardPage.euroRateCard).toBeVisible();

    // Validar presença de valores em reais (R$)
    await expect(dashboardPage.dollarRateCard).toContainText('R$');
    await expect(dashboardPage.euroRateCard).toContainText('R$');
  });
});
