import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { WaitingPage } from '../pages/WaitingPage';
import { DashboardPage } from '../pages/DashboardPage';

/**
 * Test Suite: Módulo 1 - Autenticação Federada e Controle de Sessão (AUT)
 * Traceability: US-AUT-01 (Google OAuth2), US-AUT-03 (Encerramento Seguro de Sessão - Logout)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-AUT - Autenticação e Controle de Sessão', () => {
  let loginPage: LoginPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
  });

  test('[US-AUT-01] Deve renderizar a tela de login com o botão de autenticação Google', async () => {
    // 1. ARRANGE
    await loginPage.goto();

    // 2. ACT
    await loginPage.waitForPageLoaded();
    const isGoogleButtonVisible = await loginPage.isGoogleButtonVisible();

    // 3. ASSERT
    expect(isGoogleButtonVisible).toBe(true);
    await expect(loginPage.appTitle).toBeVisible();
  });

  test('[US-AUT-01] Deve redirecionar usuários não autenticados para /login ao acessar rota protegida', async ({ page }) => {
    // 1. ARRANGE: Tentativa de acesso direto a recurso privado sem token
    const protectedUrl = '/dashboard';

    // 2. ACT: Execução da navegação direta
    await page.goto(protectedUrl);
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Validação de redirecionamento para login
    expect(page.url()).toContain('/login');
  });

  test('[US-AUT-03 - Cenário 1] Deve realizar logout a partir do cabeçalho, expurgar tokens e redirecionar para /login', async ({ page }) => {
    // 1. ARRANGE: Usuário autenticado na aplicação
    const dashboardPage = new DashboardPage(page);
    await dashboardPage.mockApiRoutes();
    await dashboardPage.setupAuthenticatedSession({
      name: 'Carlos Oliveira',
      email: 'carlos@empresa.com',
      role: 'STANDARD'
    });
    await dashboardPage.goto();
    await dashboardPage.waitForPageLoaded();

    // 2. ACT: Clicar no botão de logout no cabeçalho
    await dashboardPage.logoutFromHeader();
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Tokens expurgados do localStorage e redirecionado para /login
    expect(page.url()).toContain('/login');
    const storedToken = await page.evaluate(() => localStorage.getItem('accessToken'));
    const storedUser = await page.evaluate(() => localStorage.getItem('user'));
    expect(storedToken).toBeNull();
    expect(storedUser).toBeNull();
  });

  test('[US-AUT-03 - Cenário 2] Deve permitir logout a partir da tela de espera (Waiting)', async ({ page }) => {
    // 1. ARRANGE: Usuário pendente na rota /waiting
    const waitingPage = new WaitingPage(page);
    await waitingPage.mockApiRoutes();
    await waitingPage.setupAuthenticatedSession({
      name: 'Mariana Souza',
      role: 'UNASSIGNED'
    });
    await waitingPage.goto();
    await waitingPage.waitForPageLoaded();

    // 2. ACT: Clicar no botão de logout na tela de espera
    await waitingPage.logout();
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Redirecionado para /login e credenciais limpas
    expect(page.url()).toContain('/login');
    const storedToken = await page.evaluate(() => localStorage.getItem('accessToken'));
    expect(storedToken).toBeNull();
  });

  test('[US-AUT-03 - Cenário 3] Deve impedir acesso a rotas privadas após logout concluído', async ({ page }) => {
    // 1. ARRANGE: Usuário logado e posterior logout
    const dashboardPage = new DashboardPage(page);
    await dashboardPage.mockApiRoutes();
    await dashboardPage.setupAuthenticatedSession();
    await dashboardPage.goto();
    await dashboardPage.waitForPageLoaded();
    await dashboardPage.logoutFromHeader();
    await page.waitForLoadState('networkidle');

    // 2. ACT: Forçar tentativa de navegação direta para /settings
    await page.goto('/settings');
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Interceptado por ProtectedRoute e enviado a /login
    expect(page.url()).toContain('/login');
  });
});
