import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Dashboard view (KPI cards, balance summary, charts, currency rates)
 * Maps to US-DSH-01, US-DSH-02 and US-DSH-03
 */
export class DashboardPage extends BasePage {
  readonly pageHeading: Locator;
  readonly balanceCard: Locator;
  readonly incomeCard: Locator;
  readonly expenseCard: Locator;
  readonly yearSelect: Locator;
  readonly viewModeBothButton: Locator;
  readonly viewModeIncomeButton: Locator;
  readonly viewModeExpenseButton: Locator;
  readonly dollarRateCard: Locator;
  readonly euroRateCard: Locator;
  readonly chartContainer: Locator;

  constructor(page: Page) {
    super(page);
    this.pageHeading = page.locator('h1, h2').filter({ hasText: /dashboard|painel|visão geral|relatórios/i });
    
    // Summary Cards (Entradas, Saídas, Total Líquido)
    const summaryCards = page.locator('div.grid.grid-cols-1.sm\\:grid-cols-3 > div');
    this.incomeCard = summaryCards.nth(0).locator('p.text-3xl');
    this.expenseCard = summaryCards.nth(1).locator('p.text-3xl');
    this.balanceCard = summaryCards.nth(2).locator('p.text-3xl');
    
    // Year filter
    this.yearSelect = page.locator('select').first();

    // View mode filters
    this.viewModeBothButton = page.locator('button').filter({ hasText: /^ambos$/i });
    this.viewModeIncomeButton = page.locator('button').filter({ hasText: /^entradas$/i });
    this.viewModeExpenseButton = page.locator('button').filter({ hasText: /^saídas$/i });

    // Currency cards
    this.dollarRateCard = page.locator('div.shadow-inner').filter({ hasText: 'Dólar Americano' });
    this.euroRateCard = page.locator('div.shadow-inner').filter({ hasText: 'Euro Europeu' });

    // Chart
    this.chartContainer = page.locator('.apexcharts-canvas, div:has(> svg)');
  }

  async goto(): Promise<void> {
    await this.navigateTo('/dashboard');
  }

  async selectYear(year: string): Promise<void> {
    await this.yearSelect.selectOption(year);
  }

  async getIncomeText(): Promise<string> {
    return (await this.incomeCard.textContent()) || '';
  }

  async getExpenseText(): Promise<string> {
    return (await this.expenseCard.textContent()) || '';
  }

  async getBalanceText(): Promise<string> {
    return (await this.balanceCard.textContent()) || '';
  }

  async parseCurrencyValue(text: string): Promise<number> {
    const cleaned = text.replace(/[^\d.,-]/g, '').trim();
    if (!cleaned) return 0;
    
    // Format: 5,000.00
    if (/^-?\d{1,3}(,\d{3})*(\.\d+)?$/.test(cleaned)) {
      return parseFloat(cleaned.replace(/,/g, '')) || 0;
    }
    // Format: 5.000,00
    if (/^-?\d{1,3}(\.\d{3})*(,\d+)?$/.test(cleaned)) {
      return parseFloat(cleaned.replace(/\./g, '').replace(',', '.')) || 0;
    }
    return parseFloat(cleaned.replace(/,/g, '')) || 0;
  }
}
