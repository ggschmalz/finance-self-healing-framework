import { test, expect } from '@playwright/test';
import { HomePage } from '../pages/HomePage';

/**
 * Test Suite: Módulo 7 - Recepção, Navegação e Homepage (HOM)
 * Traceability:
 *   US-HOM-01 (Recepção e Navegação Centralizada na Homepage)
 *   US-HOM-02 (Padronização e Reordenação Estrita do Menu Lateral)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-HOM - Recepção, Navegação e Homepage', () => {
  let homePage: HomePage;

  test.beforeEach(async ({ page }) => {
    homePage = new HomePage(page);
    await homePage.mockApiRoutes();
  });

  test('[US-HOM-01] Deve renderizar a Homepage com saudação personalizada e catálogo operacional para perfil STANDARD', async ({ page }) => {
    // 1. ARRANGE
    await homePage.setupAuthenticatedSession({
      name: 'Guilherme Silva',
      email: 'guilherme@empresa.com',
      role: 'STANDARD'
    });

    // 2. ACT
    await homePage.goto();
    await homePage.waitForPageLoaded();

    // 3. ASSERT
    await expect(homePage.welcomeHeading).toBeVisible();
    await expect(homePage.welcomeHeading).toContainText('Guilherme');
    await expect(homePage.userRoleBadge).toHaveText(/usuário padrão/i);

    // Cards operacionais padrão devem estar visíveis
    await expect(homePage.cardDashboard).toBeVisible();
    await expect(homePage.cardTransactions).toBeVisible();
    await expect(homePage.cardCreditCards).toBeVisible();
    await expect(homePage.cardSettings).toBeVisible();

    // Card de usuários administrativo NÃO deve existir para perfil STANDARD
    await expect(homePage.cardUsers).toHaveCount(0);
  });

  test('[US-HOM-01] Deve renderizar a Homepage com card exclusivo de administração para perfil ADMIN', async ({ page }) => {
    // 1. ARRANGE
    await homePage.setupAuthenticatedSession({
      name: 'Administrador Chefe',
      email: 'admin@empresa.com',
      role: 'ADMIN'
    });

    // 2. ACT
    await homePage.goto();
    await homePage.waitForPageLoaded();

    // 3. ASSERT
    await expect(homePage.userRoleBadge).toHaveText(/administrador/i);
    await expect(homePage.cardUsers).toBeVisible();
  });

  test('[US-HOM-01] Deve navegar para a rota correspondente ao clicar em um card da Homepage', async ({ page }) => {
    // 1. ARRANGE
    await homePage.setupAuthenticatedSession({
      name: 'Guilherme Silva',
      role: 'STANDARD'
    });
    await homePage.goto();
    await homePage.waitForPageLoaded();

    // 2. ACT
    await homePage.clickCard(homePage.cardDashboard);

    // 3. ASSERT
    await expect(page).toHaveURL(/.*\/dashboard/);
  });

  test('[US-HOM-02] Deve validar a reordenação estrita dos itens do menu lateral', async ({ page }) => {
    // 1. ARRANGE
    await homePage.setupAuthenticatedSession({
      name: 'Guilherme Silva',
      role: 'STANDARD'
    });
    await homePage.goto();
    await homePage.waitForPageLoaded();

    // 2. ACT
    const links = await homePage.getSidebarLinkTexts();

    // 3. ASSERT: Sequência canônica estrita estabelecida na Base da Verdade (US-HOM-02)
    // Ordem esperada: Página Inicial > Relatório > Transações > Cartões de crédito > Configurações
    expect(links).toEqual([
      'Página Inicial',
      'Relatório',
      'Transações',
      'Cartões de crédito',
      'Configurações'
    ]);
  });
});
