import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

export interface CardExpenseData {
  description: string;
  amount: string;
  category: string;
  date: string;
}

/**
 * Page Object for Credit Card Invoice details (/credit-cards/invoice/:id)
 * Maps to US-CRD-05 and US-CRD-06
 */
export class InvoiceDetailPage extends BasePage {
  readonly invoiceTitle: Locator;
  readonly totalAmountText: Locator;
  readonly dueDateText: Locator;
  readonly newExpenseButton: Locator;
  readonly expenseModalTitle: Locator;
  readonly descriptionInput: Locator;
  readonly amountInput: Locator;
  readonly categoryInput: Locator;
  readonly dateInput: Locator;
  readonly saveExpenseButton: Locator;
  readonly expensesTable: Locator;
  readonly expenseRows: Locator;
  readonly backButton: Locator;

  constructor(page: Page) {
    super(page);
    this.invoiceTitle = page.locator('h2');
    this.totalAmountText = page.locator('span.text-5xl');
    this.dueDateText = page.locator('span.text-xl');
    this.newExpenseButton = page.getByRole('button', { name: /novo gasto/i });
    this.expenseModalTitle = page.locator('h3').filter({ hasText: /lançar gasto|editar gasto/i });
    this.descriptionInput = page.getByPlaceholder(/ex: compra no mercado/i);
    this.amountInput = page.getByPlaceholder('0,00');
    this.categoryInput = page.getByPlaceholder(/ex: alimentação/i);
    this.dateInput = page.locator('input[type="date"]').last();
    this.saveExpenseButton = page.getByRole('button', { name: /salvar gasto/i });
    this.expensesTable = page.locator('table');
    this.expenseRows = page.locator('table tbody tr');
    this.backButton = page.locator('button').filter({ has: page.locator('path[d*="M15 19l-7-7 7-7"]') });
  }

  async goto(invoiceId: string): Promise<void> {
    await this.navigateTo(`/credit-cards/invoice/${invoiceId}`);
  }

  async openNewExpenseModal(): Promise<void> {
    await this.newExpenseButton.click();
    await this.expenseModalTitle.waitFor({ state: 'visible' });
  }

  async fillExpenseForm(data: CardExpenseData): Promise<void> {
    await this.descriptionInput.fill(data.description);
    await this.amountInput.fill(data.amount);
    await this.categoryInput.fill(data.category);
    await this.dateInput.fill(data.date);
  }

  async submitExpense(): Promise<void> {
    await this.saveExpenseButton.click();
  }

  async addExpense(data: CardExpenseData): Promise<void> {
    await this.openNewExpenseModal();
    await this.fillExpenseForm(data);
    await this.submitExpense();
  }

  getExpenseRow(description: string): Locator {
    return this.expenseRows.filter({ hasText: description });
  }

  async editExpense(description: string, newData: Partial<CardExpenseData>): Promise<void> {
    const row = this.getExpenseRow(description);
    const editBtn = row.locator('button[title*="Editar" i], button:has(svg)').first();
    await editBtn.click();
    await this.expenseModalTitle.waitFor({ state: 'visible' });

    if (newData.description) {
      await this.descriptionInput.fill(newData.description);
    }
    if (newData.amount) {
      await this.amountInput.fill(newData.amount);
    }
    if (newData.category) {
      await this.categoryInput.fill(newData.category);
    }
    if (newData.date) {
      await this.dateInput.fill(newData.date);
    }

    await this.submitExpense();
  }

  async deleteExpense(description: string): Promise<void> {
    const row = this.getExpenseRow(description);
    const deleteBtn = row.locator('button[title*="Excluir" i], button:has(svg)').last();
    await deleteBtn.click();
  }
}
