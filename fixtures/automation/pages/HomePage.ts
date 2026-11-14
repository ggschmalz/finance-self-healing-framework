import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Homepage (/ - Recepção e Catálogo de Funcionalidades)
 * Maps to US-HOM-01 and US-HOM-02
 */
export class HomePage extends BasePage {
  readonly welcomeHeading: Locator;
  readonly userRoleBadge: Locator;
  readonly cardDashboard: Locator;
  readonly cardTransactions: Locator;
  readonly cardCreditCards: Locator;
  readonly cardSettings: Locator;
  readonly cardUsers: Locator;
  readonly sidebarNav: Locator;
  readonly sidebarNavLinks: Locator;

  constructor(page: Page) {
    super(page);
    this.welcomeHeading = page.getByTestId('welcome-heading');
    this.userRoleBadge = page.getByTestId('user-role-badge');
    this.cardDashboard = page.getByTestId('card-dashboard');
    this.cardTransactions = page.getByTestId('card-transactions');
    this.cardCreditCards = page.getByTestId('card-credit-cards');
    this.cardSettings = page.getByTestId('card-settings');
    this.cardUsers = page.getByTestId('card-users');
    
    // Refatorado para utilizar localizadores semânticos resilientes
    this.sidebarNav = page.getByRole('navigation');
    this.sidebarNavLinks = this.sidebarNav.getByRole('link');
  }

  async goto(): Promise<void> {
    await this.navigateTo('/');
  }

  async clickCard(cardLocator: Locator): Promise<void> {
    await cardLocator.waitFor({ state: 'visible' });
    await cardLocator.click();
  }

  /**
   * Retorna os textos dos links da sidebar.
   * Utiliza a contagem de elementos encontrados via getByRole para garantir resiliência.
   */
  async getSidebarLinkTexts(): Promise<string[]> {
    // Aguarda que pelo menos um link esteja visível na navegação
    await this.sidebarNavLinks.first().waitFor({ state: 'visible' });
    
    const count = await this.sidebarNavLinks.count();
    const texts: string[] = [];
    
    for (let i = 0; i < count; i++) {
      const text = await this.sidebarNavLinks.nth(i).innerText();
      if (text) {
        texts.push(text.trim());
      }
    }
    return texts;
  }
}