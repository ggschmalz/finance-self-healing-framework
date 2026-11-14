import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Users Management view (Admin role)
 * Maps to US-USR-02 and US-USR-03
 */
export class UsersPage extends BasePage {
  readonly pageHeading: Locator;
  readonly usersTable: Locator;
  readonly userRows: Locator;

  constructor(page: Page) {
    super(page);
    this.pageHeading = page.locator('h1, h2').filter({ hasText: /usuários|users/i });
    this.usersTable = page.locator('table');
    this.userRows = page.locator('table tbody tr');
  }

  async goto(): Promise<void> {
    await this.navigateTo('/users');
  }

  async getUserCount(): Promise<number> {
    return await this.userRows.count();
  }

  async findUserRow(emailOrName: string): Promise<Locator> {
    return this.userRows.filter({ hasText: emailOrName });
  }

  async changeUserRole(emailOrName: string, newRole: 'ADMIN' | 'STANDARD' | 'UNASSIGNED'): Promise<void> {
    const row = await this.findUserRow(emailOrName);
    const select = row.locator('select');
    
    // Auto-accept confirmation dialog
    this.page.once('dialog', async (dialog) => {
      await dialog.accept();
    });

    await select.selectOption(newRole);
  }

  async deleteUser(emailOrName: string): Promise<void> {
    const row = await this.findUserRow(emailOrName);
    const deleteBtn = row.locator('button').filter({ hasText: /excluir|delete/i });

    this.page.once('dialog', async (dialog) => {
      await dialog.accept();
    });

    await deleteBtn.click();
  }
}
