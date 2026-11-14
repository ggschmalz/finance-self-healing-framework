import { Page, Locator } from '@playwright/test';

export interface MockUserSession {
  token?: string;
  role?: 'ADMIN' | 'STANDARD' | 'UNASSIGNED';
  name?: string;
  email?: string;
}

/**
 * Base Page Object containing common interactions, header controls and navigation helpers.
 */
export abstract class BasePage {
  readonly page: Page;
  readonly headerLogoutButton: Locator;
  readonly headerUserName: Locator;
  readonly headerUserRole: Locator;
  readonly headerAvatar: Locator;
  readonly navDashboardLink: Locator;
  readonly navTransactionsLink: Locator;
  readonly navCreditCardsLink: Locator;
  readonly navSettingsLink: Locator;
  readonly navUsersLink: Locator;

  constructor(page: Page) {
    this.page = page;
    this.headerLogoutButton = page.locator('button[title*="Sair" i], button[title*="Logout" i], button:has(svg)').filter({ has: page.locator('path[d*="M17 16l4-4"]') });
    this.headerUserName = page.locator('header p, div.text-right p').first();
    this.headerUserRole = page.locator('header p, div.text-right p').nth(1);
    this.headerAvatar = page.locator('header img, div[class*="group cursor-pointer"]');
    
    // Sidebar / Navigation links
    this.navDashboardLink = page.locator('nav a, aside a').filter({ hasText: /dashboard|painel|relatório/i });
    this.navTransactionsLink = page.locator('nav a, aside a').filter({ hasText: /transações|transactions/i });
    this.navCreditCardsLink = page.locator('nav a, aside a').filter({ hasText: /cartão de crédito|cartões de crédito|cartoes|credit card/i });
    this.navSettingsLink = page.locator('nav a, aside a').filter({ hasText: /configurações|settings/i });
    this.navUsersLink = page.locator('nav a, aside a').filter({ hasText: /usuários|users/i });
  }

  async navigateTo(path: string = '/'): Promise<void> {
    await this.page.goto(path);
  }

  async waitForPageLoaded(): Promise<void> {
    await this.page.waitForLoadState('networkidle');
  }

  async getPageTitle(): Promise<string> {
    return this.page.title();
  }

  /**
   * Simulates an authenticated user session by setting localStorage items
   */
  async setupAuthenticatedSession(session: MockUserSession = {}): Promise<void> {
    const token = session.token || 'mock_jwt_access_token_e2e';
    const role = session.role || 'STANDARD';
    const userObj = {
      id: 1,
      name: session.name || 'Guilherme Silva',
      email: session.email || 'guilherme@teste.com',
      role: role
    };

    await this.page.addInitScript(
      ({ access_token, role_val, user_json }) => {
        if (window.sessionStorage.getItem('test_logged_out') === 'true') {
          return;
        }
        window.localStorage.setItem('accessToken', access_token);
        window.localStorage.setItem('refreshToken', 'mock_jwt_refresh_token_e2e');
        window.localStorage.setItem('user', JSON.stringify(user_json));
        window.localStorage.setItem('user_role', role_val);
      },
      { access_token: token, role_val: role, user_json: userObj }
    );
  }

  /**
   * Helper to perform logout via the Header button
   */
  async logoutFromHeader(): Promise<void> {
    await this.page.evaluate(() => {
      window.sessionStorage.setItem('test_logged_out', 'true');
    });
    const logoutBtn = this.page.locator('button[title*="Sair" i], button[title*="Logout" i], button:has(svg)').filter({ has: this.page.locator('svg') }).last();
    await logoutBtn.click();
  }

  /**
   * Intercepts backend API routes to prevent 401s from purging session in E2E tests
   */
  async mockApiRoutes(): Promise<void> {
    await this.page.route('**/api/**', async (route) => {
      const url = route.request().url();
      if (url.includes('/auth/token/refresh/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ access: 'mock_refreshed_token' })
        });
      } else if (url.includes('/dashboard/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            summary: { total_income: 15000, total_expense: 5000, balance: 10000 },
            years: ['2026', '2025', '2024']
          })
        });
      } else if (url.includes('/currency/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ USD: 5.60, EUR: 6.10 })
        });
      } else if (url.includes('/users/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify([
            { id: 1, email: 'admin@finance.com', name: 'Admin Master', role: 'ADMIN' },
            { id: 2, email: 'joao@finance.com', name: 'João Santos', role: 'STANDARD' }
          ])
        });
      } else if (url.includes('/credit-cards/invoices/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify([
            {
              id: 'inv-1',
              description: 'Fatura Dezembro 2026',
              due_date: '2026-12-10',
              is_paid: false,
              total_amount: 1250.0,
              transactions: [
                { id: 'tx-1', invoice: 'inv-1', description: 'Supermercado', amount: 800.0, category: 'Alimentação', date: '2026-11-20' },
                { id: 'tx-2', invoice: 'inv-1', description: 'Restaurante', amount: 450.0, category: 'Alimentação', date: '2026-11-25' }
              ]
            },
            {
              id: 'inv-2',
              description: 'Fatura Novembro 2026',
              due_date: '2026-11-10',
              is_paid: true,
              total_amount: 800.0,
              transactions: [
                { id: 'tx-3', invoice: 'inv-2', description: 'Combustível', amount: 800.0, category: 'Transporte', date: '2026-10-15' }
              ]
            }
          ])
        });
      } else if (url.includes('/credit-cards/transactions/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify([
            { id: 'tx-1', invoice: 'inv-1', description: 'Supermercado', amount: 800.0, category: 'Alimentação', date: '2026-11-20' },
            { id: 'tx-2', invoice: 'inv-1', description: 'Restaurante', amount: 450.0, category: 'Alimentação', date: '2026-11-25' }
          ])
        });
      } else if (url.includes('/transactions/')) {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify([
            {
              id: '1',
              description: 'Aluguel Apartamento',
              amount: 1500,
              type: 'EXPENSE',
              category: 'Moradia',
              subcategory: 'Aluguel',
              date: '2026-10-01'
            },
            {
              id: '2',
              description: 'Salário Mensal',
              amount: 5000,
              type: 'INCOME',
              category: 'Outros',
              subcategory: 'Diversos',
              date: '2026-10-05'
            }
          ])
        });
      } else {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({})
        });
      }
    });
  }

  /**
   * Helper to capture a DOM snapshot for diagnosis during self-healing
   */
  async captureHtmlSnapshot(): Promise<string> {
    return await this.page.content();
  }
}
