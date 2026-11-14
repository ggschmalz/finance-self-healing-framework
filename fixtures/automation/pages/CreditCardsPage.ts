import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export interface InvoiceData {
  description: string;
  dueDate: string;
}

/**
 * Page Object for Credit Cards invoices management (/credit-cards)
 * Maps to US-CRD-01, US-CRD-02, US-CRD-03 and US-CRD-04
 */
export class CreditCardsPage extends BasePage {
  readonly pageTitle: Locator;
  readonly pageSubtitle: Locator;
  readonly newInvoiceButton: Locator;
  readonly modalTitle: Locator;
  readonly descriptionInput: Locator;
  readonly dueDateInput: Locator;
  readonly submitInvoiceButton: Locator;
  readonly invoiceCards: Locator;
  readonly loadingState: Locator;

  constructor(page: Page) {
    super(page);
    this.pageTitle = page.locator('h2').filter({ hasText: /cartões de crédito/i });
    this.pageSubtitle = page.locator('p').filter({ hasText: /gestão de faturas/i });
    this.newInvoiceButton = page.getByTestId('btn-new-invoice');
    this.modalTitle = page.locator('h3').filter({ hasText: /nova fatura de cartão/i });
    this.descriptionInput = page.getByPlaceholder(/ex: fatura/i);
    this.dueDateInput = page.locator('input[type="date"]');
    this.submitInvoiceButton = page.getByRole('button', { name: /criar fatura/i });
    this.invoiceCards = page.locator('div[class*="rounded-[2rem]"]').filter({ hasText: /total da fatura/i });
    this.loadingState = page.locator('div').filter({ hasText: /sincronizando dados/i });
  }

  async goto(): Promise<void> {
    await this.navigateTo('/credit-cards');
  }

  async openNewInvoiceModal(): Promise<void> {
    await this.newInvoiceButton.waitFor({ state: 'visible' });
    await this.newInvoiceButton.click();
    await this.modalTitle.waitFor({ state: 'visible' });
  }

  async fillNewInvoice(data: InvoiceData): Promise<void> {
    await this.descriptionInput.fill(data.description);
    if (data.dueDate) {
      await this.dueDateInput.fill(data.dueDate);
    }
  }

  async submitInvoice(): Promise<void> {
    await this.submitInvoiceButton.click();
  }

  async createInvoice(data: InvoiceData): Promise<void> {
    await this.openNewInvoiceModal();
    await this.fillNewInvoice(data);
    await this.submitInvoice();
  }

  getInvoiceCardByTitle(title: string): Locator {
    return this.invoiceCards.filter({ hasText: title }).first();
  }

  async togglePaymentStatus(cardLocator: Locator): Promise<void> {
    const toggleBtn = cardLocator.getByRole('button', { name: /marcar como/i });
    await toggleBtn.click();
  }

  async navigateToInvoiceDetails(cardLocator: Locator): Promise<void> {
    const detailsBtn = cardLocator.getByRole('button', { name: /ver detalhes/i });
    await detailsBtn.click();
  }
}
