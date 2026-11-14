# História de Uso: US-AUT-03 - Encerramento Seguro de Sessão (Logout)

## 1. Metadados
- **Módulo:** Módulo 1 - Autenticação Federada e Controle de Sessão (AUT)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-AUT-05`

## 2. Descrição Funcional
> **COMO UM** Usuário autenticado  
> **EU QUERO** Encerrar minha sessão explicitamente através de um botão de saída  
> **PARA QUE** Meus dados financeiros permaneçam protegidos contra acessos não autorizados no dispositivo.

## 3. Critérios de Aceitação
1. **Cenário 1: Logout realizado a partir do cabeçalho da aplicação**
   - **Dado que** o usuário está autenticado e visualizando qualquer tela privada,
   - **Quando** o usuário clica no botão de logout no cabeçalho (`Header.tsx`),
   - **Então** as chaves `accessToken`, `refreshToken` e `user` devem ser expurgadas do `localStorage`,
   - **E** a aplicação deve redirecionar o usuário imediatamente para a tela `/login`.

2. **Cenário 2: Logout a partir da tela de espera (Waiting)**
   - **Dado que** um usuário pendente (`UNASSIGNED`) está na rota `/waiting`,
   - **Quando** ele clica no botão de sair/logout na tela de espera,
   - **Então** o armazenamento local deve ser limpo e o usuário deve ser redirecionado para `/login`.

3. **Cenário 3: Tentativa de acesso a rotas privadas após logout**
   - **Dado que** o logout foi concluído,
   - **Quando** o usuário tenta acessar via barra de endereços as URLs `/`, `/dashboard` ou `/settings`,
   - **Então** o componente `ProtectedRoute` deve interceptar e redirecionar compulsoriamente para `/login`.

## 4. Passos de Teste (Setup Inicial)
1. Efetuar login com usuário válido e certificar que a rota atual é `/`.
2. Localizar no cabeçalho o botão de logout contendo o ícone de saída e tooltip `Sair` / `Logout` (seletor resiliente a internacionalização: `button[title="Sair"], button[title="Logout"]` ou `getByRole('button', { name: /sair|logout/i })`).
3. Clicar no botão de logout.
4. Validar se a URL atual mudou para `/login`.
5. Executar inspeção do navegador: verificar se `localStorage.getItem('accessToken') === null`.
6. Tentar forçar navegação direta para `/dashboard` e confirmar redirecionamento para `/login`.
