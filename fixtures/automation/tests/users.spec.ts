import { test, expect } from '@playwright/test';
import { WaitingPage } from '../pages/WaitingPage';
import { UsersPage } from '../pages/UsersPage';

/**
 * Test Suite: Módulo 2 - Gestão de Acesso Baseada em Funções (RBAC) e Administração (USR)
 * Traceability: US-USR-01 (Bloqueio Preventivo de Usuário Pendente), US-USR-02 (Gestão Administrativa)
 * Pattern: Arrange, Act, Assert (AAA) + Page Object Model (POM)
 */
test.describe('US-USR - Controle de Acesso e Gestão de Usuários', () => {

  test('[US-USR-01 - Cenário 1] Deve redirecionar automaticamente usuário pendente (UNASSIGNED) para /waiting', async ({ page }) => {
    // 1. ARRANGE: Usuário com perfil UNASSIGNED
    const waitingPage = new WaitingPage(page);
    await waitingPage.mockApiRoutes();
    await waitingPage.setupAuthenticatedSession({
      name: 'Lucas Ferreira',
      email: 'lucas@teste.com',
      role: 'UNASSIGNED'
    });

    // 2. ACT: Tentar acessar a home do sistema
    await page.goto('/');
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Redirecionamento forçado para a tela de espera
    expect(page.url()).toContain('/waiting');
  });

  test('[US-USR-01 - Cenário 2] Deve exibir dados informativos e status pendente na tela de espera', async ({ page }) => {
    // 1. ARRANGE: Sessão de usuário pendente
    const waitingPage = new WaitingPage(page);
    await waitingPage.mockApiRoutes();
    await waitingPage.setupAuthenticatedSession({
      name: 'Lucas Ferreira',
      role: 'UNASSIGNED'
    });

    // 2. ACT: Navegar para /waiting
    await waitingPage.goto();
    await waitingPage.waitForPageLoaded();

    // 3. ASSERT: Elementos visuais esperados
    await expect(waitingPage.greetingTitle).toContainText('Lucas');
    await expect(waitingPage.pendingStatusBadge).toBeVisible();
    await expect(waitingPage.logoutButton).toBeVisible();
  });

  test('[US-USR-01 - Cenário 3] Deve bloquear tentativa de navegação direta para /dashboard para usuário pendente', async ({ page }) => {
    // 1. ARRANGE: Sessão de usuário pendente
    const waitingPage = new WaitingPage(page);
    await waitingPage.mockApiRoutes();
    await waitingPage.setupAuthenticatedSession({ role: 'UNASSIGNED' });

    // 2. ACT: Tentar forçar a rota protegida /dashboard
    await page.goto('/dashboard');
    await page.waitForLoadState('networkidle');

    // 3. ASSERT: Deve retornar compulsoriamente para /waiting
    expect(page.url()).toContain('/waiting');
  });

  test('[US-USR-02] Deve permitir que um Administrador acesse a página de gestão de usuários', async ({ page }) => {
    // 1. ARRANGE: Sessão autenticada com papel de ADMIN
    const usersPage = new UsersPage(page);
    await usersPage.mockApiRoutes();
    await usersPage.setupAuthenticatedSession({
      name: 'Admin Master',
      email: 'admin@finance.com',
      role: 'ADMIN'
    });

    // 2. ACT: Acessar a página de usuários
    await usersPage.goto();
    await usersPage.waitForPageLoaded();

    // 3. ASSERT: Cabeçalho da página de usuários visível
    await expect(usersPage.pageHeading).toBeVisible();
  });
});
