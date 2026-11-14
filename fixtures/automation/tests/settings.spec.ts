import { test, expect } from '@playwright/test';
import { SettingsPage } from '../pages/SettingsPage';

/**
 * Test Suite: Módulo 5 - Customização, Preferências e Internacionalização (CFG)
 * Traceability: US-CFG-01 (Modo Escuro e Paletas), US-CFG-02 (Moeda e Idioma)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-CFG - Customização e Preferências', () => {
  let settingsPage: SettingsPage;

  test.beforeEach(async ({ page }) => {
    settingsPage = new SettingsPage(page);
    // ARRANGE: Interceptar chamadas e iniciar com sessão autenticada padrão
    await settingsPage.mockApiRoutes();
    await settingsPage.setupAuthenticatedSession();
    await settingsPage.goto();
    await settingsPage.waitForPageLoaded();
  });

  test('[US-CFG-01 - Cenário 1] Deve ativar e alternar o Modo Escuro', async ({ page }) => {
    // 1. ARRANGE: Verificar estado inicial (geralmente claro por padrão)
    const initialDarkMode = await settingsPage.isDarkModeActive();

    // 2. ACT: Clicar no alternador de Modo Escuro
    await settingsPage.toggleDarkMode();

    // 3. ASSERT: Validar injeção da classe 'dark' e localStorage
    const newDarkMode = await settingsPage.isDarkModeActive();
    expect(newDarkMode).toBe(!initialDarkMode);

    const storedDarkMode = await page.evaluate(() => localStorage.getItem('darkMode'));
    expect(storedDarkMode).toBe(newDarkMode ? 'true' : 'false');
  });

  test('[US-CFG-01 - Cenário 2] Deve aplicar paleta de cores personalizada (Lavanda e Verde)', async ({ page }) => {
    // 1. ARRANGE: Página de configurações pronta

    // 2. ACT: Selecionar paleta Lavanda
    await settingsPage.selectPalette('LAVENDER');

    // 3. ASSERT: Elemento raiz deve conter a classe 'palette-lavender'
    const lavenderClass = await settingsPage.getActivePaletteClass();
    expect(lavenderClass).toBe('palette-lavender');

    // 4. ACT 2: Selecionar paleta Verde
    await settingsPage.selectPalette('GREEN');

    // 5. ASSERT 2: Elemento raiz deve agora conter 'palette-green'
    const greenClass = await settingsPage.getActivePaletteClass();
    expect(greenClass).toBe('palette-green');
  });

  test('[US-CFG-01 - Cenário 3] Deve persistir preferências visuais após recarregamento (F5)', async ({ page }) => {
    // 1. ARRANGE: Ativar paleta Lavanda
    await settingsPage.selectPalette('LAVENDER');
    expect(await settingsPage.getActivePaletteClass()).toBe('palette-lavender');

    // 2. ACT: Recarregar a página no navegador
    await page.reload();
    await settingsPage.waitForPageLoaded();

    // 3. ASSERT: Preferência restaurada sem regressão
    const restoredPalette = await settingsPage.getActivePaletteClass();
    expect(restoredPalette).toBe('palette-lavender');
  });

  test('[US-CFG-02] Deve alterar a moeda e idioma do sistema e salvar no armazenamento local', async ({ page }) => {
    // 1. ARRANGE: Seletores visíveis
    await expect(settingsPage.currencySelect).toBeVisible();
    await expect(settingsPage.languageSelect).toBeVisible();

    // 2. ACT: Alterar Moeda para Dólar (USD) e Idioma para Inglês (en-US)
    await settingsPage.selectCurrency('USD');
    await settingsPage.selectLanguage('en-US');

    // 3. ASSERT: Validar que os seletores refletem o novo valor e o localStorage foi atualizado
    await expect(settingsPage.currencySelect).toHaveValue('USD');
    await expect(settingsPage.languageSelect).toHaveValue('en-US');

    const storedCurrency = await page.evaluate(() => localStorage.getItem('currency'));
    const storedLanguage = await page.evaluate(() => localStorage.getItem('language'));
    expect(storedCurrency).toBe('USD');
    expect(storedLanguage).toBe('en-US');
  });
});
