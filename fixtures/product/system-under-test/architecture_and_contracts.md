# Contexto da Aplicação: Finance App (Sistema Sob Teste - SUT)

Este documento detalha a arquitetura, modelo de domínio, fluxos de segurança, contratos de API e componentes de interface gráfica da aplicação **Finance App**, composta por `./finance-app-backend` e `./finance-app-frontend`. Esta aplicação constitui o **Sistema Sob Teste (SUT - *System Under Test*)** sobre o qual as *skills*, agentes inteligentes e scripts de automação atuarão.

---

## 1. Visão Geral e Propósito de Negócio

O **Finance App** é uma plataforma web moderna de gestão financeira pessoal e controle orçamentário. O sistema permite que usuários finais acompanhem suas receitas e despesas, categorizem lançamentos, monitorem balanços mensais e analisem métricas consolidadas em painéis visuais interativos.

Além da gestão contábil, o sistema incorpora um modelo rigoroso de **Controle de Acesso Baseado em Funções (RBAC - *Role-Based Access Control*)**, permitindo que administradores aprovem e gerenciem contas de novos usuários que ingressam na plataforma via autenticação federada.

---

## 2. Arquitetura Geral da Solução

```
+-----------------------------------------------------------------------------------+
|                            FRONTEND (SPA - React 19)                              |
|                                                                                   |
|  [Vite + TypeScript]  <--->  [Tailwind CSS]  <--->  [React Router v7 / Protected]  |
|         |                                                       |                 |
|         v                                                       v                 |
|  [Axios Interceptors]                                 [ApexCharts / Lucide / i18n]|
|   - Token Ingestion                                                               |
|   - Auto-Refresh 401 Queue                                                        |
+-----------------------------------------------------------------------------------+
                                         |
                                         | HTTP / JSON (REST API)
                                         v
+-----------------------------------------------------------------------------------+
|                         BACKEND (Django 6 + DRF REST API)                         |
|                                                                                   |
|  [finance_app_backend/urls.py] ---> [CORS Middleware & JWT Authentication]        |
|                                         |                                         |
|                 +-----------------------+-----------------------+                 |
|                 v                                               v                 |
|       [App: transactions]                             [Google OAuth2 SDK]         |
|  - TransactionViewSet (User Isolation)             - id_token.verify_oauth2_token |
|  - DashboardView (Aggregations)                                                   |
|  - UserListView & UserDetailView (Admin RBAC)                                     |
|                 |                                                                 |
|                 v                                                                 |
|  [Camada de Persistência / ORM]                                                   |
|  - Prod: PostgreSQL (AWS RDS / Beanstalk)                                         |
|  - Test: SQLite (em memória / test_db.sqlite3)                                    |
+-----------------------------------------------------------------------------------+
```

---

## 3. Backend (`finance-app-backend`)

### 3.1. Stack Tecnológico
- **Framework:** Python 3.14 / Django 6.0.5
- **API Toolkit:** Django REST Framework (DRF)
- **Autenticação:** `djangorestframework-simplejwt` + `google-auth` (`id_token`)
- **Integração Externa:** `django-cors-headers`
- **Banco de Dados:**
  - *Produção/Desenvolvimento:* PostgreSQL
  - *Ambiente de Teste Automatizado:* SQLite (`IS_TESTING = 'test' in sys.argv`)

### 3.2. Modelo de Dados e Domínio

#### A. Modelo `Profile` (Controle de Acesso e RBAC)
Vinculado em relação 1:1 (`OneToOneField`) com o modelo padrão `User` do Django.
- **Campos:**
  - `user`: Chave estrangeira única apontando para `User` (`on_delete=models.CASCADE`, `related_name='profile'`).
  - `role`: CharField com escolhas:
    - `UNASSIGNED` (*Aguardando Atribuição* - papel padrão ao criar usuário via sinal `post_save`).
    - `STANDARD` (*Padrão* - acesso operacional às suas próprias transações e dashboard).
    - `ADMIN` (*Administrador* - acesso operacional e gestão completa de usuários da plataforma).
  - `updated_at`: DateTimeField atualizado automaticamente.
- **Sinais (*Signals*):**
  - `post_save` em `User` dispara `create_user_profile`, garantindo que todo novo usuário possua imediatamente um `Profile` com papel `UNASSIGNED`.

#### B. Modelo `Transaction` (Lançamento Financeiro)
Entidade contábil central da aplicação.
- **Campos:**
  - `user`: Chave estrangeira (`ForeignKey`) para `User` (`related_name='transactions'`). Garante isolamento estrito de dados entre inquilinos (*multi-tenancy* lógico por usuário).
  - `description`: CharField (até 255 caracteres).
  - `amount`: DecimalField (`max_digits=10`, `decimal_places=2`). Representa o valor monetário absoluto.
  - `type`: CharField com escolhas `INCOME` (*Entrada/Receita*) e `EXPENSE` (*Saída/Despesa*).
  - `category`: CharField (até 100 caracteres).
  - `subcategory`: CharField (até 100 caracteres, opcional/anulável).
  - `date`: DateField (data de competência do lançamento).
  - `created_at`: DateTimeField gerado automaticamente no insert (`auto_now_add=True`).

#### C. Modelo `CreditCardInvoice` (Fatura de Cartão)
Entidade agrupadora de despesas de cartão com base no ciclo de fechamento/vencimento mensal.
- **Campos:**
  - `user`: Chave estrangeira (`ForeignKey`) para `User` (`related_name='card_invoices'`).
  - `due_date`: DateField (data de vencimento que define o impacto no fluxo de caixa e Dashboard).
  - `is_paid`: BooleanField (`default=False`), indicando liquidação da fatura.
  - `description`: CharField (até 255 caracteres, ex.: "Fatura Agosto/2026").
  - `created_at`: DateTimeField (`auto_now_add=True`).

#### D. Modelo `CreditCardTransaction` (Lançamento na Fatura de Cartão)
Despesa individual contraída pelo cartão de crédito pertencente a uma fatura específica.
- **Campos:**
  - `invoice`: Chave estrangeira (`ForeignKey`) para `CreditCardInvoice` (`related_name='card_transactions'`, `on_delete=models.CASCADE`).
  - `description`: CharField (até 255 caracteres).
  - `amount`: DecimalField (`max_digits=10`, `decimal_places=2`).
  - `category`: CharField (até 100 caracteres).
  - `date`: DateField (data real da realização da compra).

### 3.3. Permissões Customizadas (`transactions/permissions.py`)
1. **`IsAdminUser`:** Concede acesso somente a usuários autenticados cujo perfil associado seja `profile.role == 'ADMIN'`.
2. **`IsStandardOrAdmin`:** Concede acesso a usuários autenticados cujo papel seja `STANDARD` ou `ADMIN`. **Bloqueia expressamente** usuários com perfil `UNASSIGNED` (retornando status HTTP 403 Forbidden).

### 3.4. Contratos de API (Endpoints REST)

| Método | Endpoint | Permissão | Descrição / Payload | Status Codes |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/google/` | `AllowAny` | Autenticação Google. Payload: `{"credential": "<id_token>"}`. Cria/busca `User`, gera tokens JWT e retorna dados do perfil. | `200 OK`, `400 Bad Request`, `401 Unauthorized` |
| `POST` | `/api/auth/token/refresh/` | `AllowAny` | Atualização do token de acesso expirado. Payload: `{"refresh": "<refresh_token>"}`. Retorna `{"access": "<new_token>"}`. | `200 OK`, `401 Unauthorized` |
| `GET` | `/api/transactions/` | `IsStandardOrAdmin` | Lista transações do usuário logado. Suporta paginação (50/página) e ordenação por `-date`. | `200 OK`, `401 Unauthorized`, `403 Forbidden` |
| `POST` | `/api/transactions/` | `IsStandardOrAdmin` | Cria nova transação para o usuário logado. Payload: `description`, `amount`, `type` (`INCOME`/`EXPENSE`), `category`, `subcategory` (opcional), `date` (`YYYY-MM-DD`). | `201 Created`, `400 Bad Request`, `403 Forbidden` |
| `GET` | `/api/transactions/<id>/` | `IsStandardOrAdmin` | Detalhes de uma transação específica pertencente ao usuário. | `200 OK`, `404 Not Found` |
| `PUT/PATCH` | `/api/transactions/<id>/` | `IsStandardOrAdmin` | Atualização completa ou parcial de uma transação do usuário. | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/transactions/<id>/` | `IsStandardOrAdmin` | Remoção definitiva da transação. | `204 No Content`, `404 Not Found` |
| `GET` | `/api/credit-cards/invoices/` | `IsStandardOrAdmin` | Listagem das faturas do usuário logado ordenadas por `-due_date`. Retorna lista contendo `id`, `description`, `due_date`, `is_paid`, `total_amount` e `transactions`. | `200 OK`, `401 Unauthorized`, `403 Forbidden` |
| `POST` | `/api/credit-cards/invoices/` | `IsStandardOrAdmin` | Cria nova fatura vinculada ao usuário. Payload: `description`, `due_date`. | `201 Created`, `400 Bad Request`, `403 Forbidden` |
| `GET` | `/api/credit-cards/invoices/<id>/` | `IsStandardOrAdmin` | Consulta detalhada de uma fatura específica e suas compras. | `200 OK`, `404 Not Found` |
| `PATCH` | `/api/credit-cards/invoices/<id>/` | `IsStandardOrAdmin` | Atualização parcial da fatura (ex.: alternar `is_paid`). | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/credit-cards/invoices/<id>/` | `IsStandardOrAdmin` | Exclusão definitiva de fatura e remoção em cascata dos gastos vinculados. | `204 No Content`, `404 Not Found` |
| `GET` | `/api/credit-cards/transactions/` | `IsStandardOrAdmin` | Lista gastos de cartão do usuário. Aceita query param `?invoice=<invoice_id>`. | `200 OK`, `401 Unauthorized` |
| `POST` | `/api/credit-cards/transactions/` | `IsStandardOrAdmin` | Lança gasto na fatura. Payload: `invoice`, `description`, `amount`, `category`, `date`. | `201 Created`, `400 Bad Request` |
| `PATCH` | `/api/credit-cards/transactions/<id>/` | `IsStandardOrAdmin` | Edição de um gasto de cartão existente. | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/credit-cards/transactions/<id>/` | `IsStandardOrAdmin` | Exclusão individual de gasto de cartão. | `204 No Content`, `404 Not Found` |
| `GET` | `/api/dashboard/` | `IsStandardOrAdmin` | Métricas agregadas. Aceita parâmetro query `?year=YYYY` (padrão: ano corrente). Consolida receitas/despesas de transações ordinárias e soma despesas de faturas de cartão no mês de seu respectivo vencimento (`invoice__due_date`), inserindo a categoria "Cartão de Crédito" em `category_distribution`. Retorna: `summary` (`total_income`, `total_expense`, `balance`), `monthly_evolution` (12 meses com receitas e despesas agregadas), `category_distribution`. | `200 OK`, `403 Forbidden` |
| `GET` | `/api/users/` | `IsAdminUser` | Listagem administrativa de todos os usuários cadastrados e seus perfis/papéis. | `200 OK`, `403 Forbidden` |
| `GET` | `/api/users/<id>/` | `IsAdminUser` | Consulta detalhada do usuário e perfil. | `200 OK`, `404 Not Found` |
| `PATCH` | `/api/users/<id>/` | `IsAdminUser` | Atualização de papel administrativo. Payload: `{"role": "STANDARD" | "ADMIN" | "UNASSIGNED"}`. | `200 OK`, `400 Bad Request`, `403 Forbidden` |
| `DELETE` | `/api/users/<id>/` | `IsAdminUser` | Exclusão de conta de usuário da base. | `204 No Content`, `404 Not Found` |

---

## 4. Frontend (`finance-app-frontend`)

### 4.1. Stack Tecnológico
- **Framework & Runtime:** React 19 + TypeScript + Vite 8
- **Estilização:** Tailwind CSS 3.4 (com suporte a Dark Mode e transições elegantes)
- **Roteamento:** `react-router-dom` v7
- **Cliente HTTP:** `axios` com interceptors avançados
- **Autenticação Visual:** `@react-oauth/google`
- **Visualização de Dados:** `apexcharts` / `react-apexcharts`
- **Ícones & Internacionalização:** `lucide-react`, `i18next` (suporte a Português e Inglês)

### 4.2. Estrutura de Rotas e Navegação

```
/ (Rotas Públicas)
└── /login                  -> Tela de Login com botão federado do Google

/ (Rotas Privadas Protegidas - Requer Autenticação e role != UNASSIGNED)
├── /                       -> Homepage de Recepção (Boas-vindas e Catálogo de Acesso Rápido)
├── /transactions           -> Gestão de Lançamentos Financeiros (Transações de Receitas/Despesas)
├── /dashboard              -> Dashboard Analítico / Relatório Orçamentário Anual
├── /credit-cards           -> Visão de Faturas de Cartão (Listagem, Status, Totais)
├── /credit-cards/invoice/:id -> Detalhamento e Gestão de Compras da Fatura
├── /settings               -> Configurações de Usuário (Moeda, Idioma, Tema)
└── /waiting                -> Tela de Bloqueio Amigável (usuários com role UNASSIGNED)

/ (Rotas Administrativas - Requer role == ADMIN)
└── /users                  -> Painel de Controle e Gestão de Permissões de Usuários
```

#### 4.2.1. Hierarquia e Ordenação Estrita do Menu Lateral (Sidebar)
O componente estrutural `Layout.tsx` define a ordem dos links de navegação (`navItems`) que deve ser mantida de forma idêntica e sem variações:
1. **Página Inicial** (`/`) - Acessível a `STANDARD` e `ADMIN`.
2. **Relatório** (`/dashboard`) - Acessível a `STANDARD` e `ADMIN`.
3. **Transações** (`/transactions`) - Acessível a `STANDARD` e `ADMIN`.
4. **Cartões de crédito** (`/credit-cards`) - Acessível a `STANDARD` e `ADMIN`.
5. **Usuários** (`/users`) - Condicional: Renderizado exclusivamente para `ADMIN`.
6. **Configurações** (`/settings`) - Acessível a `STANDARD` e `ADMIN`.

### 4.3. Gerenciamento de Sessão e Interceptador Axios (`src/services/api.ts`)
- **Token Ingestion:** Toda requisição anexa automaticamente o cabeçalho `Authorization: Bearer <accessToken>` recuperado do `localStorage`.
- **Tratamento de 401 e Refresh Concorrente:**
  - Quando a API responde `401 Unauthorized`, o interceptor enfileira requisições concorrentes e aciona `/api/auth/token/refresh/`.
  - Se a renovação obtiver sucesso, as requisições pendentes são reprocessadas de forma transparente para o usuário.
  - Se o refresh falhar (token expirado), o `localStorage` é expurgado e a aplicação força redirecionamento imediato para `/login`.
- **Tratamento de 403 Forbidden:**
  - Se a API retornar 403 e o usuário possuir o perfil `UNASSIGNED`, o sistema redireciona autonomamente para a rota `/waiting`.

### 4.4. Mapeamento de Telas, Componentes e Atributos de Teste (`data-testid`)

Para viabilizar a automação resiliente e a interação via agentes, o frontend conta com seletores semânticos e identificadores explícitos:

#### A. Página Inicial / Homepage (`/` - `Home.tsx`)
- `data-testid="welcome-heading"`: Título com saudação nominal amigável (ex.: "Olá, Guilherme!").
- `data-testid="user-role-badge"`: Badge visual indicativo do papel ativo (`STANDARD` ou `ADMIN`).
- `data-testid="card-dashboard"`: Card interativo de atalho para o módulo de Relatórios / Dashboard.
- `data-testid="card-transactions"`: Card interativo de atalho para a gestão de Transações.
- `data-testid="card-credit-cards"`: Card interativo de atalho para faturas de Cartões de Crédito.
- `data-testid="card-settings"`: Card interativo de atalho para Configurações do sistema.
- `data-testid="card-users"`: Card exclusivo para administradores (`ADMIN`) para gerenciamento de usuários.

#### B. Página de Transações (`/transactions` - `Transactions.tsx`)
- `data-testid="page-title"`: Título principal da página.
- `data-testid="btn-new-transaction"`: Botão principal para disparar modal de cadastro de transação.
- `data-testid="search-input"`: Campo de busca reativo em tempo real (filtra por descrição, categoria, subcategoria ou data).
- `data-testid="btn-open-filters"`: Botão para abrir o modal de filtros avançados.
- `data-testid="btn-clear-filters"`: Limpeza de todos os filtros ativos.
- `data-testid="btn-apply-filters"`: Confirmação e aplicação de filtros selecionados.
- **Componentes Embutidos:**
  - `Summary.tsx`: Cards de resumo de Receitas, Despesas e Saldo Atual calculados dinamicamente com base nas transações filtradas.
  - `TransactionForm.tsx`: Formulário de criação/edição com controle de alterações não salvas (`isFormDirty`).
  - `ConfirmModal.tsx`: Modal disparado para confirmar descarte de alterações não salvas ou exclusão definitiva de registro.
  - `TransactionTable.tsx`: Tabela de listagem contendo botões de editar e excluir por linha.

#### C. Mapeamento de Categorias de Negócio
O sistema adota a taxonomia oficial de categorias e subcategorias:
- **Moradia:** Aluguel, Energia, Água, Internet.
- **Alimentação:** Supermercado, Delivery, Restaurante.
- **Transporte:** Combustível, Uber, Transporte Público.
- **Lazer:** Cinema, Shows, Assinaturas.
- **Saúde:** Plano de Saúde, Farmácia, Consultas.
- **Outros:** Diversos.

#### C. Página do Dashboard (`/dashboard` - `Dashboard.tsx`)
- Seletor de Ano (dropdown com disparo reativo para a API).
- Cards de Métricas Consolidadas (Receitas Totais, Gastos Totais, Saldo Anual).
- Gráfico de Barras/Linha (Evolução mensal de receitas vs. despesas ao longo dos 12 meses).
- Gráfico Donut/Pizza (Distribuição percentual de despesas por categoria).

#### D. Página Administrativa de Usuários (`/users` - `Users.tsx`)
- Tabela com contadores de usuários por função (`Total`, `Administradores`, `Padrão`, `Aguardando`).
- Ações por usuário: alteração dinâmica do papel através de dropdown e botão de exclusão de usuário com modal de confirmação.

#### E. Página de Configurações (`/settings` - `Settings.tsx`)
- Seletor de Moeda: Suporte a Real (`R$`), Dólar (`$`) e Euro (`€`), persistido no `currencyService`.
- Seletor de Idioma: Alternância dinâmica entre Português (`pt`) e Inglês (`en`) via `i18n`.

#### F. Página de Cartões de Crédito (`/credit-cards` - `CreditCardPage.tsx`)
- `data-testid="btn-new-invoice"`: Botão para abrir modal de criação de fatura (`Modal.tsx`).
- `data-testid="invoice-card"`: Card representativo de cada fatura com título, data de vencimento formatada e montante total.
- `data-testid="btn-toggle-payment"`: Botão de ação rápida para alternar entre "Marcar como Pago" e "Marcar como Pendente".
- Botão "Ver Detalhes" para navegar até `/credit-cards/invoice/:id`.

#### G. Página de Detalhes da Fatura (`/credit-cards/invoice/:id` - `InvoiceDetailPage.tsx`)
- Header com descrição da fatura, total acumulado e data de vencimento.
- `data-testid="btn-new-card-expense"`: Botão para abrir modal de lançamento de gasto com máscara monetária.
- Tabela com listagem de despesas (descrição, categoria, data e valor monetário formatado) e ações de editar e excluir por item.

---

## 5. Matriz de Cenários Críticos para Automação de Testes e Agentes

A tabela a seguir consolida os principais fluxos operacionais que devem ser cobertos pelo framework de testes automatizados e supervisionados pelos agentes de IA:

| ID | Área / Domínio | Tipo de Teste | Descrição do Cenário | Oráculo Esperado (Critério de Sucesso) |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Autenticação / RBAC | E2E & API | Login de usuário recém-registrado com status `UNASSIGNED`. | Redirecionamento bloqueado para `/waiting`; requisições às rotas de transações retornam HTTP 403 Forbidden. |
| **TC-02** | Gestão de Usuários | E2E & API | Administrador altera papel do usuário de `UNASSIGNED` para `STANDARD`. | Usuário atualizado no banco; próximo login do usuário obtém acesso completo a `/transactions` e `/dashboard`. |
| **TC-03** | Isolamento de Dados | API (Integração) | Usuário A tenta consultar ou alterar transação criada pelo Usuário B via ID direto na URL. | API retorna HTTP 404 Not Found (ou filtra estritamente `user=request.user`), garantindo isolamento total. |
| **TC-04** | Ciclo de Vida (CRUD) | E2E | Criação de transação de despesa ("Supermercado", R$ 250,50, Categoria Alimentação). | Registro salvo na base; exibido no topo da tabela; card de despesas no `Summary` incrementado em R$ 250,50. |
| **TC-05** | Consistência Contábil | E2E & API | Criação de transação de receita (R$ 3.000) e despesa (R$ 1.200). Validação no Dashboard. | No `/dashboard`, `total_income` = 3000, `total_expense` = 1200, `balance` = 1800. Gráficos refletem valores exatos. |
| **TC-06** | Filtros Avançados | E2E | Aplicação de múltiplos filtros combinados (Ano + Tipo EXPENSE + Categoria Moradia). | Tabela renderiza apenas registros que atendem cumulativamente a todos os critérios; contadores ajustados. |
| **TC-07** | Validação de Entrada | E2E & API | Envio de formulário com campos obrigatórios vazios ou valor monetário negativo/inválido. | Formulário bloqueia submissão com mensagens de erro na UI; API rejeita com HTTP 400 Bad Request. |
| **TC-08** | Prevenção de Descarte | E2E | Usuário preenche formulário, altera dados e clica fora ou no botão fechar. | Modal `ConfirmModal` é exibido advertindo sobre alterações não salvas antes de fechar. |
| **TC-09** | Resiliência & Self-Healing | E2E (Agêntico) | Simulação de alteração cosmética em seletor de classe/botão no DOM do React. | Agente intercepta falha, consulta árvore de acessibilidade/DOM, auto-repara o localizador e conclui o teste com êxito. |
| **TC-10** | Internacionalização | E2E | Troca de idioma para Inglês em `/settings`. | Todos os cabeçalhos, títulos de tabelas e botões renderizam os textos correspondentes em inglês. |
| **TC-11** | Cartão de Crédito e Regime M+1 | E2E & API | Criação de fatura com vencimento em Fevereiro e lançamento de compras efetuadas em Janeiro. | Total acumulado na fatura; no `/dashboard`, Janeiro não exibe a despesa e Fevereiro exibe a categoria "Cartão de Crédito" agregada. |

---

## 6. Oportunidades e Alvos para o Framework de IA Generativa

O Finance App apresenta as características ideais para atestar a eficácia de um framework agêntico de testes:
1. **Frontend Reativo em React com Tailwind:** A constante evolução de componentes reativos e classes utilitárias é o cenário canônico onde testes convencionais baseados em XPath/CSS sofrem quebras falsas-positivas, tornando o mecanismo de **Self-Healing** indispensável.
2. **Dependência de Oráculos Semânticos Reais:** A validação do Dashboard e do sumário contábil exige que os agentes realizem inferência lógica sobre cálculos e somas acumuladas, superando os limites da automação rasa baseada apenas em asserções de status HTTP.
3. **Múltiplos Níveis de Permissão (RBAC):** Permite avaliar a habilidade dos agentes em sintetizar matrizes de testes de segurança cobrindo papéis `UNASSIGNED`, `STANDARD` e `ADMIN`.
