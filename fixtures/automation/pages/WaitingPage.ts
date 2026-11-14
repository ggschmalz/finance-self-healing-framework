import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Waiting Approval view (Pending User status: UNASSIGNED)
 * Maps to US-USR-01 and US-AUT-03
 */
export class WaitingPage extends BasePage {
  readonly greetingTitle: Locator;
  readonly pendingStatusBadge: Locator;
  readonly descriptionText: Locator;
  readonly logoutButton: Locator;

  constructor(page: Page) {
    super(page);
    this.greetingTitle = page.locator('h2').filter({ hasText: /olá|hello/i });
    this.pendingStatusBadge = page.locator('text=/Status: Pendente|Pendente/i');
    this.descriptionText = page.locator('p').filter({ hasText: /aprovação|liberação|waiting/i });
    this.logoutButton = page.locator('button').filter({ hasText: /sair|logout/i });
  }

  async goto(): Promise<void> {
    await this.navigateTo('/waiting');
  }

  async logout(): Promise<void> {
    await this.logoutButton.click();
  }
}
