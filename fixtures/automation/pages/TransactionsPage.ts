import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export interface TransactionData {
  description: string;
  amount: string;
  type?: 'INCOME' | 'EXPENSE';
  category?: string;
  subcategory?: string;
  date?: string;
}

/**
 * Page Object for Transactions CRUD, filtering and Table view
 * Maps to US-TRN-01, US-TRN-02, US-TRN-03, US-TRN-04, US-TRN-05 and US-TRN-06
 */
export class TransactionsPage extends BasePage {
  readonly newTransactionButton: Locator;
  readonly modalTitle: Locator;
  readonly descriptionInput: Locator;
  readonly amountInput: Locator;
  readonly categorySelect: Locator;
  readonly subcategorySelect: Locator;
  readonly dateInput: Locator;
  readonly saveButton: Locator;
  readonly cancelButton: Locator;
  readonly closeModalButton: Locator;
  readonly searchInput: Locator;
  readonly transactionsTable: Locator;
  
  // Discard Confirmation Modal (US-TRN-06)
  readonly confirmModalTitle: Locator;
  readonly confirmModalCancelButton: Locator;
  readonly confirmModalAcceptButton: Locator;

  constructor(page: Page) {
    super(page);
    this.newTransactionButton = page.getByRole('button', { name: /nova transação|new transaction|\+ nova/i });
    this.modalTitle = page.locator('[data-testid="modal-title"], h3:has-text("Lançar Nova Transação")');
    this.descriptionInput = page.getByTestId('input-description').or(page.getByLabel(/descrição/i));
    this.amountInput = page.getByTestId('input-amount').or(page.getByLabel(/valor/i));
    this.categorySelect = page.getByTestId('select-category').or(page.getByLabel(/categoria/i));
    this.subcategorySelect = page.getByTestId('select-subcategory').or(page.getByLabel(/subcategoria/i));
    this.dateInput = page.getByTestId('input-date').or(page.getByLabel(/data/i));
    this.saveButton = page.getByRole('button', { name: /confirmar|salvar|save|adicionar/i });
    this.cancelButton = page.getByRole('button', { name: /cancelar|cancel/i });
    this.closeModalButton = page.getByTestId('modal-close-button');
    this.searchInput = page.getByPlaceholder(/pesquisar|buscar|search/i);
    this.transactionsTable = page.locator('table');

    // Confirm Modal Locators (US-TRN-06)
    this.confirmModalTitle = page.getByRole('heading', { name: /cancelar lançamento|descartar/i });
    this.confirmModalCancelButton = page.getByTestId('btn-cancel-confirm').or(page.getByRole('button', { name: /^cancelar$/i })).last();
    this.confirmModalAcceptButton = page.getByTestId('btn-accept-confirm').or(page.getByRole('button', { name: /descartar/i })).last();
  }

  async goto(): Promise<void> {
    await this.navigateTo('/transactions');
  }

  async openNewTransactionModal(): Promise<void> {
    await this.newTransactionButton.click();
  }

  async fillTransactionForm(data: TransactionData): Promise<void> {
    if (data.description) {
      await this.descriptionInput.fill(data.description);
    }
    if (data.amount) {
      await this.amountInput.fill(data.amount);
    }
    if (data.date && (await this.dateInput.isVisible())) {
      await this.dateInput.fill(data.date);
    }
  }

  async submitTransaction(): Promise<void> {
    await this.saveButton.click();
  }

  async createTransaction(data: TransactionData): Promise<void> {
    await this.openNewTransactionModal();
    await this.fillTransactionForm(data);
    await this.submitTransaction();
  }

  async searchTransaction(query: string): Promise<void> {
    await this.searchInput.fill(query);
  }

  async clearSearch(): Promise<void> {
    await this.searchInput.fill('');
  }

  async attemptCloseModal(): Promise<void> {
    await this.closeModalButton.click();
  }

  async confirmDiscard(): Promise<void> {
    await this.confirmModalAcceptButton.click();
  }

  async cancelDiscard(): Promise<void> {
    await this.confirmModalCancelButton.click();
  }

  async getTableRowCount(): Promise<number> {
    return await this.transactionsTable.locator('tbody tr').count();
  }
}
