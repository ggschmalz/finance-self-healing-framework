import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Page Object for Settings and Preferences view (Dark mode, palettes, currency, language)
 * Maps to US-CFG-01 and US-CFG-02
 */
export class SettingsPage extends BasePage {
  readonly pageTitle: Locator;
  readonly darkModeToggle: Locator;
  readonly defaultPaletteButton: Locator;
  readonly lavenderPaletteButton: Locator;
  readonly greenPaletteButton: Locator;
  readonly currencySelect: Locator;
  readonly languageSelect: Locator;

  constructor(page: Page) {
    super(page);
    this.pageTitle = page.locator('[data-testid="page-title"], h2:has-text("Configurações"), h2:has-text("Settings")');
    this.darkModeToggle = page.locator('button:has-text("LUA"), button:has-text("SOL"), button[class*="rounded-full"]').filter({ has: page.locator('svg') }).first();
    this.defaultPaletteButton = page.locator('button').filter({ hasText: /padrão|default/i });
    this.lavenderPaletteButton = page.locator('button').filter({ hasText: /lavanda|lavender/i });
    this.greenPaletteButton = page.locator('button').filter({ hasText: /verde|green/i });
    this.currencySelect = page.locator('select#currency');
    this.languageSelect = page.locator('select#language');
  }

  async goto(): Promise<void> {
    await this.navigateTo('/settings');
  }

  async toggleDarkMode(): Promise<void> {
    await this.darkModeToggle.click();
  }

  async selectPalette(palette: 'DEFAULT' | 'LAVENDER' | 'GREEN'): Promise<void> {
    if (palette === 'DEFAULT') {
      await this.defaultPaletteButton.click();
    } else if (palette === 'LAVENDER') {
      await this.lavenderPaletteButton.click();
    } else if (palette === 'GREEN') {
      await this.greenPaletteButton.click();
    }
  }

  async selectCurrency(currency: 'BRL' | 'USD' | 'EUR'): Promise<void> {
    await this.currencySelect.selectOption(currency);
  }

  async selectLanguage(lang: 'pt-BR' | 'en-US'): Promise<void> {
    await this.languageSelect.selectOption(lang);
  }

  async isDarkModeActive(): Promise<boolean> {
    return await this.page.evaluate(() => document.documentElement.classList.contains('dark'));
  }

  async getActivePaletteClass(): Promise<string | null> {
    return await this.page.evaluate(() => {
      const classList = Array.from(document.documentElement.classList);
      return classList.find(c => c.startsWith('palette-')) || null;
    });
  }
}
