import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Login and Authentication view
 */
export class LoginPage extends BasePage {
  readonly loginHeading: Locator;
  readonly googleLoginButton: Locator;
  readonly appTitle: Locator;

  constructor(page: Page) {
    super(page);
    this.loginHeading = page.locator('h1, h2').filter({ hasText: /login|entrar|acessar|monetizai/i });
    this.googleLoginButton = page.locator('button, div[role="button"]').filter({ hasText: /google/i });
    this.appTitle = page.getByRole('heading', { name: /monetizai/i });
  }

  async goto(): Promise<void> {
    await this.navigateTo('/login');
  }

  async clickGoogleLogin(): Promise<void> {
    await this.googleLoginButton.click();
  }

  async isGoogleButtonVisible(): Promise<boolean> {
    if (await this.googleLoginButton.isVisible()) {
      return true;
    }
    // Google Identity Services (GSI) renders the button inside an iframe in production
    try {
      const googleIframeButton = this.page.frameLocator('iframe').locator('button, div[role="button"]').first();
      await googleIframeButton.waitFor({ state: 'visible', timeout: 5000 });
      return true;
    } catch {
      const iframe = this.page.locator('iframe[src*="google"], iframe[id*="gsi"], iframe');
      return await iframe.first().isVisible();
    }
  }
}
