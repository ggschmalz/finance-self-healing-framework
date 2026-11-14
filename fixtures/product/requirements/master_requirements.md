# Documento Mestre de Requisitos (Setup do Projeto)

## 1. Identificação do Projeto
- **Nome do Sistema:** MonetizAI (Finance App)
- **Data de Início:** 2026-10-09
- **Responsável (Analista/QA):** Guilherme / Equipe de Engenharia de Qualidade e Sistemas Agênticos
- **Versão da Especificação:** 1.0.0
- **Repositórios do Sistema Sob Teste (SUT):**
  - Backend: `./finance-app-backend` (Django 6.0, Django REST Framework, SimpleJWT, Google OAuth2, PostgreSQL/SQLite)
  - Frontend: `./finance-app-frontend` (React 19, TypeScript, Vite, Tailwind CSS, React Router v7, Axios, ApexCharts, i18next)

---

## 2. Contexto e Descrição Geral
> **Propósito do Sistema:**  
> O **MonetizAI (Finance App)** é uma aplicação web completa de gestão financeira pessoal e controle orçamentário analítico. O sistema permite que usuários monitorem suas receitas e despesas, apliquem categorização e subcategorização detalhada, analisem métricas financeiras consolidadas (balanço líquido, evolução mensal e distribuição de gastos) e configurem preferências regionais e estéticas.
>
> **Problema que Resolve:**  
> Centraliza e desmistifica a gestão contábil individual com rigor de isolamento de dados (*multi-tenancy* lógico por usuário), provendo inteligência orçamentária visual e integração com cotações cambiais em tempo real, mitigando erros de lançamento e perda de histórico financeiro.
>
> **Público-Alvo e Controle de Acesso:**  
> Indivíduos que necessitam de organização orçamentária rigorosa, operando sob uma estrutura de **Controle de Acesso Baseado em Funções (RBAC - *Role-Based Access Control*)** em que novos usuários passam por aprovação de administradores antes de obterem acesso operacional às ferramentas da plataforma.

---

## 3. Módulos Principais
Os módulos a seguir delimitam as fronteiras operacionais do sistema e configuram os alvos prioritários de validação para o **Agente Controlador Tático** e o **Agente Controlador Executivo**:

1. **Módulo 1 - Autenticação Federada e Controle de Sessão (AUT):**  
   Gerencia a autenticação social via Google OAuth2, geração e validação de tokens JWT (Access e Refresh), injeção dinâmica de credenciais e renovação automática de sessão em falhas HTTP 401.
2. **Módulo 2 - Gestão de Acesso Baseada em Funções (RBAC) e Administração de Usuários (USR):**  
   Controla os papéis de acesso (`UNASSIGNED`, `STANDARD`, `ADMIN`), bloqueio preventivo de usuários pendentes em tela amigável (`/waiting`), listagem administrativa, alteração de permissões e remoção de contas.
3. **Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN):**  
   Engloba o ciclo de vida completo (CRUD) de transações monetárias (receitas e despesas), validações de campos, isolamento estrito de dados por usuário, filtros multicritério, busca textual e prevenção contra descarte acidental de dados.
4. **Módulo 4 - Análise Consolidada e Inteligência Financeira - Dashboard (DSH):**  
   Processa agregações anuais de receitas e despesas, gera séries temporais de evolução mensal, distribui gastos por categoria, integra cotações de moedas internacionais em tempo real e calcula oráculos contábeis de liquidez.
5. **Módulo 5 - Customização, Preferências e Internacionalização (CFG):**  
   Controla a experiência do usuário, englobando alternância de tema (Claro/Escuro), seleção de paleta visual (Padrão, Lavanda, Verde), moeda corrente de exibição (BRL, USD, EUR) e internacionalização dinâmica (Português/Inglês).
6. **Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD):**  
   Centraliza o controle orçamentário de gastos via cartão de crédito em faturas mensais delimitadas por data de vencimento (`due_date`), gerenciando compras individuais, recálculo contínuo do total acumulado, status de pagamento (Pendente/Pago) e apropriação por regime de competência de vencimento ($M+1$) no Dashboard.
7. **Módulo 7 - Recepção, Navegação e Homepage (HOM):**  
   Centraliza a experiência de entrada do usuário através de uma Homepage de recepção com saudação personalizada e catálogo de cards navegáveis de acordo com o papel RBAC (`STANDARD` / `ADMIN`), estabelecendo ainda a padronização e ordenação estrita da hierarquia do menu lateral de navegação.

---

## 4. Glossário do Domínio
Glossário canônico de termos técnicos e jargões de negócio, estruturado para fundamentar a interpretação semântica e a síntese de oráculos pelos **Agentes LLM** durante as fases de geração de testes, planejamento e auto-reparo (*self-healing*):

- **SUT (*System Under Test*):** O sistema sob teste, composto conjuntamente pela API REST em Django e pela Single Page Application (SPA) em React.
- **RBAC (*Role-Based Access Control*):** Mecanismo de controle de acesso fundamentado em papéis atribuídos ao perfil do usuário (`Profile.role`).
- **Papel `UNASSIGNED` (Pendente / Aguardando Atribuição):** Estado inicial padrão de qualquer conta recém-registrada via Google OAuth2. Possui acesso restrito apenas à rota `/waiting`, sendo expressamente proibido de interagir com transações ou relatórios.
- **Papel `STANDARD` (Padrão / Operacional):** Usuário habilitado a gerenciar exclusivamente suas próprias transações financeiras e visualizar seus dashboards analíticos.
- **Papel `ADMIN` (Administrador):** Usuário com prerrogativas totais no sistema, incluindo a visualização da listagem global de usuários, promoção/rebaixamento de papéis e exclusão definitiva de contas.
- **JWT (*JSON Web Token*):** Padrão de token utilizado para autorização stateless, subdividido em `access token` (curta duração, autoriza requisições) e `refresh token` (longa duração, utilizado para renovar o access token).
- **Isolamento de Inquilino (*Tenant Isolation*):** Garantia arquitetural de que um usuário nunca poderá ler, alterar ou deletar registros de transações ou faturas pertencentes a outro usuário, mesmo fornecendo identificadores diretos na URL.
- **Transação (`Transaction`):** Registro financeiro unitário caracterizado por valor monetário, tipo (`INCOME` ou `EXPENSE`), data de competência, categoria e subcategoria opcional.
- **Receita (`INCOME`):** Entrada monetária positiva que incrementa o saldo líquido.
- **Despesa (`EXPENSE`):** Saída monetária que decrementa o saldo líquido.
- **Saldo Líquido / Balanço (*Balance*):** Diferença matemática exata entre a soma de todas as receitas e a soma de todas as despesas em um determinado período ($\text{Balance} = \sum \text{Income} - \sum \text{Expense}$).
- **Fatura de Cartão (`CreditCardInvoice`):** Agrupador contábil de despesas de cartão associado a um usuário, com identificador descritivo, data de vencimento (`due_date`) e indicador de liquidação (`is_paid`).
- **Gasto de Cartão (`CreditCardTransaction`):** Despesa monetária individual efetuada via cartão de crédito e vinculada a uma fatura específica, caracterizada por descrição, categoria, valor e data efetiva da compra.
- **Data de Vencimento (`due_date`):** Data limite para pagamento de uma fatura de cartão. Define o momento exato em que a despesa acumulada da fatura impacta o saldo e a evolução mensal do Dashboard.
- **Regime de Competência por Vencimento ($M+1$):** Princípio contábil onde os gastos ocorridos no mês da compra não debitam o caixa imediatamente, sendo apropriados como saída financeira no mês e ano do vencimento da fatura.
- **Status de Liquidação da Fatura:** Estado operacional binário da fatura: `Pendente` (`is_paid = false`) ou `Pago` (`is_paid = true`).
- **Formulário Sujo (*Dirty Form*):** Estado da interface gráfica no qual o usuário alterou pelo menos um campo de entrada sem submeter ou cancelar formalmente a operação, exigindo modal de confirmação antes do descarte.
- **Oráculo de Teste (*Test Oracle*):** Mecanismo determinístico utilizado para verificar se o comportamento real do SUT coincide com o comportamento esperado de negócio.

---

## 5. Diretrizes do Orquestrador (Tolerância a Falhas)
Diretrizes e políticas operacionais para orientação dos **Agentes de Execução e Orquestração** diante de discrepâncias, quebras de localizadores ou exceções durante a execução automatizada:

- **Nível de Logging Padrão:** `INFO` (em execuções nominais de pipeline) e `DEBUG` (quando ativado o ciclo de auto-reparo ou diagnóstico de falhas).
- **Tratamento de Exceções Comuns e Planos de Contingência:**
  - **`ACT_ERROR_AUTH_401` (Sessão Expirada ou Token Inválido):**  
    *Ação de Contingência:* O agente executor deve interceptar a falha, verificar a presença de `refreshToken` no `localStorage`. Caso ausente ou recusado pela API, executar o plano de reautenticação `login_usuario` via Google OAuth2 mock e retomar a jornada a partir do ponto de interrupção.
  - **`ACT_ERROR_ACCESS_403` (Acesso Proibido):**  
    *Ação de Contingência:* Verificar se o usuário autenticado possui papel `UNASSIGNED`. Se afirmativo, validar se o redirecionamento para a rota `/waiting` ocorreu conforme o esperado; caso o teste esperasse permissão administrativa, acionar o plano de promoção `elevar_papel_para_admin` via banco/API antes de reportar defeito.
  - **`ACT_ERROR_LOCATOR_NOT_FOUND` (Fragilidade de Seletor UI / DOM Alterado):**  
    *Ação de Contingência:* Acionar o **Mecanismo de Self-Healing**. O agente não deve abortar imediatamente o teste; deve extrair a árvore de acessibilidade (`accessibility snapshot`) ou fragmento HTML relevante, identificar o elemento correspondente com base no atributo `data-testid` ou papel semântico WAI-ARIA, atualizar o localizador no script e reexecutar a ação.
  - **`ACT_ERROR_INTEGRITY_MISMATCH` (Falha de Oráculo Matemático):**  
    *Ação de Contingência:* Registrar como **Falha Crítica Funcional** (`CRITICAL_BUG`). Não aplicar auto-reparo em oráculos de dados; capturar os valores recebidos do backend vs. os valores calculados no teste e gerar relatório de discrepância contábil.
  - **`ACT_ERROR_RATE_LIMIT_CURRENCY` (Indisponibilidade da API de Câmbio):**  
    *Ação de Contingência:* O sistema prevê fallback estático (USD = 5.00, EUR = 5.40). O agente deve aceitar os valores de fallback como comportamento nominal em caso de falha externa de rede, sem invalidar o teste do dashboard.

---

## 6. Especificação Detalhada de Requisitos, Regras de Negócio e Restrições

### 6.1. Módulo 1: Autenticação Federada e Controle de Sessão (AUT)

#### Requisitos Funcionais (RF)
- **RF-AUT-01 (Login com Google OAuth2):** O sistema deve autenticar usuários a partir do envio da credencial federada do Google (`credential`) ao endpoint `POST /api/auth/google/`.
  - *Pré-condições:* Token JWT válido emitido pelos serviços do Google Identity Services.
  - *Ação:* Envio do payload `{"credential": "<id_token>"}` via frontend ou chamada REST.
  - *Pós-condições (Adições):* Sessão criada; par de tokens JWT (`access` e `refresh`) retornado; usuário registrado ou recuperado no banco.
  - *Oráculo de Teste:* Status HTTP `200 OK`; resposta contém chaves `access`, `refresh` e objeto `user` com `email`, `name`, `picture` e `role`.
- **RF-AUT-02 (Criação Sob Demanda de Usuário e Perfil):** Caso o email validado pelo Google não exista na base, o sistema deve criar automaticamente um registro no modelo `User` e vincular um registro no modelo `Profile`.
  - *Pré-condições:* Email inexistente na tabela `auth_user`.
  - *Ação:* Autenticação bem-sucedida via `POST /api/auth/google/`.
  - *Pós-condições (Adições):* Novo `User` criado; novo `Profile` criado com `role = 'UNASSIGNED'`.
  - *Oráculo de Teste:* Status HTTP `200 OK`; no banco de dados, `Profile.objects.get(user__email=email).role == 'UNASSIGNED'`.
- **RF-AUT-03 (Renovação de Token de Acesso):** O sistema deve fornecer um endpoint `POST /api/auth/token/refresh/` para emitir um novo `access token` utilizando um `refresh token` válido.
  - *Pré-condições:* `refresh token` válido não expirado.
  - *Ação:* Requisição com payload `{"refresh": "<refresh_token>"}`.
  - *Pós-condições (Adições):* Novo token de acesso gerado.
  - *Oráculo de Teste:* Status HTTP `200 OK`; objeto retornado contém `{ "access": "<novo_token>" }`.
- **RF-AUT-04 (Injeção de Cabeçalho de Autorização):** O cliente frontend deve interceptar todas as requisições HTTP para a API protegida e anexar automaticamente o cabeçalho `Authorization: Bearer <accessToken>`.
  - *Pré-condições:* Usuário autenticado com `accessToken` armazenado no `localStorage`.
  - *Ação:* Disparo de qualquer chamada HTTP via serviço `api.ts` (exceto `/auth/google/`).
  - *Oráculo de Teste:* Requisição contém cabeçalho `Authorization` com o token Bearer válido.
- **RF-AUT-05 (Encerramento de Sessão - Logout):** O sistema deve permitir que o usuário encerre sua sessão ativa a qualquer momento.
  - *Pré-condições:* Usuário logado.
  - *Ação:* Clique no botão de logout no cabeçalho ou na tela de espera.
  - *Pós-condições (Remoções):* Chaves `accessToken`, `refreshToken` e `user` expurgadas do `localStorage`. Redirecionamento forçado para `/login`.
  - *Oráculo de Teste:* URL da aplicação muda para `/login`; `localStorage.getItem('accessToken') === null`.

#### Regras de Negócio (RN)
- **RN-AUT-01 (Validação Criptográfica Externa):** Toda credencial do Google recebida no backend deve ser verificada pelo SDK oficial `google.oauth2.id_token.verify_oauth2_token` confrontando o Client ID configurado (`GOOGLE_OAUTH2_CLIENT_ID`).
- **RN-AUT-02 (Rejeição de Token Inválido/Expirado):** Requisições para `/api/auth/google/` com token inválido, adulterado ou expirado devem ser rejeitadas imediatamente com código de erro HTTP `401 Unauthorized` e mensagem descritiva.
- **RN-AUT-03 (Auto-Refresh Transparente e Fila de Concorrência):** Ao receber um status HTTP `401` em chamadas protegidas, o interceptor do frontend não deve deslogar imediatamente; deve pausar requisições concorrentes em uma fila (`failedQueue`), tentar renovar o token via `/api/auth/token/refresh/` e, em caso de sucesso, reexecutar as requisições pendentes de forma transparente.
- **RN-AUT-04 (Expurgo de Sessão por Refresh Expirado):** Se a tentativa de renovação do token de acesso falhar (refresh token inválido/expirado), todo o estado de autenticação local deve ser eliminado e o navegador deve ser redirecionado para a tela `/login`.

#### Restrições Técnicas (RT)
- **RT-AUT-01 (Segurança de Credenciais):** Segredos de OAuth2 e chaves de assinatura JWT nunca devem ser expostos em código-fonte público, devendo ser injetados exclusivamente por variáveis de ambiente (`.env`).
- **RT-AUT-02 (Stateless Backend):** O backend não deve manter sessões baseadas em cookies ou memória de servidor (`django_session`), operando estritamente em padrão stateless com tokens JWT criptografados.

---

### 6.2. Módulo 2: Gestão de Acesso Baseada em Funções (RBAC) e Administração (USR)

#### Requisitos Funcionais (RF)
- **RF-USR-01 (Bloqueio de Acesso para Usuários Não Atribuídos):** O sistema deve impedir o acesso de usuários com papel `UNASSIGNED` às áreas operacionais e administrativas.
  - *Pré-condições:* Usuário autenticado com `user.profile.role == 'UNASSIGNED'`.
  - *Ação:* Tentativa de acessar `/`, `/dashboard`, `/settings` ou `/users`.
  - *Pós-condições:* Redirecionamento forçado para a rota `/waiting`.
  - *Oráculo de Teste:* Rota atual é `/waiting`; mensagem "Aguardando Atribuição" visível; requisições diretas de API retornam HTTP `403 Forbidden`.
- **RF-USR-02 (Listagem Administrativa de Usuários):** O sistema deve disponibilizar aos administradores uma interface e endpoint para consultar todos os usuários cadastrados e seus respectivos perfis.
  - *Pré-condições:* Usuário autenticado com papel `ADMIN`.
  - *Ação:* Acesso à rota `/users` ou requisição `GET /api/users/`.
  - *Oráculo de Teste:* Status HTTP `200 OK`; listagem exibida em tabela contendo Nome, Email, Papel e Data de Registro.
- **RF-USR-03 (Alteração Administrativa de Papel):** O administrador deve ter a capacidade de alterar o papel de qualquer usuário cadastrado para `UNASSIGNED`, `STANDARD` ou `ADMIN`.
  - *Pré-condições:* Usuário logado é `ADMIN`; usuário alvo existe na base.
  - *Ação:* Requisição `PATCH /api/users/<id>/` com payload `{"role": "<NOVA_ROLE>"}`.
  - *Pós-condições (Adições/Remoções):* O registro `Profile.role` do usuário alvo é atualizado na base.
  - *Oráculo de Teste:* Status HTTP `200 OK`; resposta contém o papel atualizado; no banco de dados o valor é persistido.
- **RF-USR-04 (Exclusão Administrativa de Conta de Usuário):** O administrador deve poder remover permanentemente uma conta de usuário do sistema.
  - *Pré-condições:* Usuário logado é `ADMIN`; confirmação positiva via diálogo nativo do navegador (`window.confirm`).
  - *Ação:* Requisição `DELETE /api/users/<id>/`.
  - *Pós-condições (Remoções):* Registro de `User` e seu `Profile` associado removidos da base de dados (exclusão em cascata).
  - *Oráculo de Teste:* Status HTTP `204 No Content`; usuário deixa de existir na listagem e na base.
- **RF-USR-05 (Proteção de Rota Administrativa no Frontend):** O sistema não deve exibir links de administração nem permitir acesso à rota `/users` para usuários com papel diferente de `ADMIN`.
  - *Pré-condições:* Usuário logado possui papel `STANDARD` ou `UNASSIGNED`.
  - *Ação:* Navegação direta para a URL `/users`.
  - *Oráculo de Teste:* Menu de navegação lateral não renderiza o item "Usuários"; tentativa de acesso direto redireciona para `/`.

#### Regras de Negócio (RN)
- **RN-USR-01 (Hierarquia e Isolamento de Permissões):**
  - Usuários `UNASSIGNED`: Permissão apenas de autenticação e visualização da tela de pendência (`/waiting`).
  - Usuários `STANDARD`: Permissão de leitura e escrita restrita às suas próprias transações e dashboard.
  - Usuários `ADMIN`: Prerrogativa plena de gestão de contas e acesso operacional padrão.
- **RN-USR-02 (Proteção de Endpoints de Usuários):** As views `UserListView` e `UserDetailView` devem exigir estritamente a permissão `IsAdminUser`. Qualquer requisição efetuada por usuários `STANDARD` ou `UNASSIGNED` deve ser rejeitada com código HTTP `403 Forbidden`.
- **RN-USR-03 (Confirmação Prévia para Ações Destrutivas):** Nenhuma alteração de papel ou exclusão de usuário pode ser executada sem que haja uma confirmação explícita na UI (diálogo nativo ou modal de confirmação).

#### Restrições Técnicas (RT)
- **RT-USR-01 (Integridade Referencial em Cascata):** O vínculo entre `User` e `Profile` deve utilizar `models.CASCADE`, garantindo que a remoção de um usuário apague seu perfil sem deixar registros órfãos.
- **RT-USR-02 (Sincronização Reativa via Signals):** A criação de perfis deve ser desacoplada da view de login e garantida no nível do ORM do Django através de um receiver do sinal `post_save` do modelo `User`.

---

### 6.3. Módulo 3: Gestão de Lançamentos Financeiros e Transações (TRN)

#### Requisitos Funcionais (RF)
- **RF-TRN-01 (Criação de Transação Financeira):** O sistema deve permitir o cadastro de novas transações financeiras com valor, descrição, data, categoria, subcategoria e tipo.
  - *Pré-condições:* Usuário autenticado com papel `STANDARD` ou `ADMIN`.
  - *Ação:* Submissão do formulário na rota `/` disparando `POST /api/transactions/` com payload válido:
    `{"description": "Mercado", "amount": 250.50, "type": "EXPENSE", "category": "Alimentação", "subcategory": "Supermercado", "date": "2026-10-09"}`.
  - *Pós-condições (Adições):* Nova transação persistida associada ao `user=request.user`.
  - *Oráculo de Teste:* Status HTTP `201 Created`; registro inserido na tabela da UI; card de resumo atualizado.
- **RF-TRN-02 (Listagem Isolada de Transações):** O sistema deve retornar apenas as transações cadastradas pelo usuário autenticado, ordenadas por data decrescente.
  - *Pré-condições:* Usuário autenticado (`STANDARD` ou `ADMIN`).
  - *Ação:* Requisição `GET /api/transactions/`.
  - *Oráculo de Teste:* Status HTTP `200 OK`; cada item retornado pertence estritamente ao usuário autenticado (`user_id == request.user.id`).
- **RF-TRN-03 (Atualização de Transação):** O sistema deve permitir que o proprietário edite todos os campos de uma transação existente.
  - *Pré-condições:* Transação pertencente ao usuário logado; formulário aberto em modo edição.
  - *Ação:* Envio de `PUT /api/transactions/<id>/` com dados atualizados.
  - *Pós-condições:* Dados modificados no banco e na interface.
  - *Oráculo de Teste:* Status HTTP `200 OK`; dados atualizados refletidos na linha correspondente da tabela.
- **RF-TRN-04 (Exclusão Definitiva de Transação):** O sistema deve permitir que o proprietário exclua permanentemente uma transação.
  - *Pré-condições:* Transação pertencente ao usuário logado; confirmação no `ConfirmModal`.
  - *Ação:* Requisição `DELETE /api/transactions/<id>/`.
  - *Pós-condições (Remoções):* Registro removido da tabela e da base de dados.
  - *Oráculo de Teste:* Status HTTP `204 No Content`; linha removida da tabela da UI; recalculado o valor no `Summary`.
- **RF-TRN-05 (Resumo Contábil Reativo - Summary Cards):** A tela de transações deve exibir três cartões de métricas consolidadas calculadas em tempo real com base nos lançamentos filtrados:
  - Total de Receitas (`Summary.income`): soma dos lançamentos com `type === 'INCOME'`.
  - Total de Despesas (`Summary.expense`): soma dos lançamentos com `type === 'EXPENSE'`.
  - Saldo Total (`Summary.total`): diferença direta entre receitas e despesas.
  - *Oráculo de Teste:* Elementos `[data-testid="summary-income"]`, `[data-testid="summary-expense"]` e `[data-testid="summary-total"]` exibem valores rigorosamente compatíveis com a soma dos dados da tabela.
- **RF-TRN-06 (Filtros Multicritério Avançados):** O sistema deve permitir a filtragem combinada de transações por Tipo (`ALL`, `INCOME`, `EXPENSE`), Ano (`ALL` ou anos disponíveis), Categoria e Subcategoria através de modal dedicado.
  - *Pré-condições:* Transações renderizadas na interface.
  - *Ação:* Seleção de critérios no modal de filtros e acionamento de "Aplicar Filtros".
  - *Oráculo de Teste:* Apenas registros que atendam cumulativamente a todos os filtros permanecem visíveis; botão de filtros exibe indicador ativo (`*`).
- **RF-TRN-07 (Busca Textual em Tempo Real):** O campo de pesquisa da interface deve filtrar reativamente a listagem por correspondência parcial (case-insensitive) em Descrição, Categoria, Subcategoria ou Data.
  - *Ação:* Digitação no campo `[data-testid="search-input"]`.
  - *Oráculo de Teste:* Registros que não contenham o termo digitado em nenhum dos campos citados são ocultados imediatamente.
- **RF-TRN-08 (Mapeamento Dinâmico de Categoria e Subcategoria):** Ao selecionar uma categoria no formulário ou filtros, o dropdown de subcategorias deve se ajustar dinamicamente, exibindo apenas as subcategorias correspondentes e desabilitando-se caso nenhuma categoria esteja selecionada.
  - *Oráculo de Teste:* Selecionar "Moradia" disponibiliza apenas "Aluguel", "Energia", "Água", "Internet"; desmarcar categoria desabilita o campo de subcategoria.
- **RF-TRN-09 (Prevenção contra Perda Acidental de Dados):** Se o usuário iniciar a digitação no formulário de transação e tentar fechar o modal sem salvar, um modal de confirmação (`ConfirmModal`) deve ser exibido.
  - *Pré-condições:* `isFormDirty === true`.
  - *Ação:* Clique no botão fechar ou fora do modal.
  - *Oráculo de Teste:* O modal de edição não fecha; o `ConfirmModal` é aberto solicitando confirmação do descarte.

#### Regras de Negócio (RN)
- **RN-TRN-01 (Isolamento Estrito de Tenant por Usuário):** O backend deve forçar o vínculo do usuário autenticado no método `perform_create` do `TransactionViewSet` e filtrar o queryset estritamente por `Transaction.objects.filter(user=self.request.user)`.
- **RN-TRN-02 (Bloqueio de Acesso Cruzado - Injeção de ID):** Qualquer tentativa de consultar, alterar ou excluir transação de terceiros por meio de ID forçado na URL deve resultar em status HTTP `404 Not Found` (devido ao escopo restrito do queryset).
- **RN-TRN-03 (Taxonomia Oficial de Categorias):** O sistema adota a taxonomia oficial:
  - *Moradia:* Aluguel, Energia, Água, Internet.
  - *Alimentação:* Supermercado, Delivery, Restaurante.
  - *Transporte:* Combustível, Uber, Transporte Público.
  - *Lazer:* Cinema, Shows, Assinaturas.
  - *Saúde:* Plano de Saúde, Farmácia, Consultas.
  - *Outros:* Diversos.
- **RN-TRN-04 (Obrigatoriedade e Precisão de Dados):**
  - `description`: Obrigatório, texto de até 255 caracteres.
  - `amount`: Obrigatório, valor monetário decimal positivo com 2 casas decimais.
  - `type`: Obrigatório, exclusivamente `INCOME` ou `EXPENSE`.
  - `category`: Obrigatório, pertencente à taxonomia oficial.
  - `subcategory`: Opcional, mas se preenchida deve pertencer à categoria selecionada.
  - `date`: Obrigatório, formato de data ISO `YYYY-MM-DD`.
- **RN-TRN-05 (Consistência Visual de Saldos Negativos):** Quando o saldo total no card de resumo for menor que zero, o elemento `[data-testid="card-total"]` deve adotar coloração vermelha (`bg-red-600`); quando maior ou igual a zero, deve adotar a cor tema padrão (`bg-brand-600`).

#### Restrições Técnicas (RT)
- **RT-TRN-01 (Precisão Monetária):** O campo `amount` deve ser armazenado como `DecimalField(max_digits=10, decimal_places=2)` para evitar erros de arredondamento de ponto flutuante IEEE 754.
- **RT-TRN-02 (Ordenação e Paginação Padrão):** O endpoint de transações deve retornar registros ordenados decrescentemente por data (`-date`), com paginação padrão de 50 itens por página.

---

### 6.4. Módulo 4: Análise Consolidada e Inteligência Financeira - Dashboard (DSH)

#### Requisitos Funcionais (RF)
- **RF-DSH-01 (Consulta de Métricas Anuais Agregadas):** O sistema deve fornecer o endpoint `GET /api/dashboard/?year=YYYY` que retorna as agregações anuais calculadas para o usuário autenticado.
  - *Pré-condições:* Usuário autenticado (`STANDARD` ou `ADMIN`).
  - *Ação:* Chamada à rota `/dashboard` ou endpoint da API.
  - *Oráculo de Teste:* Status HTTP `200 OK`; resposta contém estrutura JSON com `year`, `summary` (`total_income`, `total_expense`, `balance`), `monthly_evolution` (12 meses) e `category_distribution`.
- **RF-DSH-02 (Filtragem de Dashboard por Ano):** O usuário deve poder alternar o ano de análise no dropdown da página `/dashboard`, disparando a recomputação imediata de todos os gráficos e cards.
  - *Pré-condições:* Transações existentes em diferentes anos.
  - *Ação:* Seleção de um novo ano no seletor de anos.
  - *Oráculo de Teste:* Gráficos e cartões atualizam exibindo apenas dados referentes ao ano escolhido.
- **RF-DSH-03 (Gráfico de Evolução Mensal de Receitas vs. Despesas):** O sistema deve renderizar um gráfico de área temporal contendo 12 pontos (Janeiro a Dezembro) demonstrando a evolução das receitas e despesas do ano selecionado.
  - *Oráculo de Teste:* O componente ApexCharts é renderizado com dados contendo as séries temporais corretas de cada mês.
- **RF-DSH-04 (Alternância de Séries Visuais):** O usuário deve poder alternar a exibição do gráfico de evolução entre três modos: "AMBOS" (receitas e despesas), "ENTRADAS" (apenas receitas) ou "SAÍDAS" (apenas despesas).
  - *Oráculo de Teste:* Clicar em "ENTRADAS" renderiza somente a série verde; clicar em "SAÍDAS" renderiza somente a série vermelha; clicar em "AMBOS" renderiza ambas.
- **RF-DSH-05 (Distribuição de Despesas por Categoria):** O backend deve agregar e ordenar as despesas por categoria de forma decrescente pelo volume monetário total gasto no ano.
  - *Oráculo de Teste:* O array `category_distribution` no payload da API possui objetos `{ "category": "...", "amount": ... }` ordenados do maior montante para o menor.
- **RF-DSH-06 (Integração com Cotações de Câmbio em Tempo Real):** O sistema deve consultar cotações comerciais atualizadas do Dólar (USD) e Euro (EUR) em relação ao Real (BRL) via serviço `currencyService`.
  - *Oráculo de Teste:* A página do dashboard renderiza os cartões de cotação com as bandeiras dos EUA e União Europeia contendo os valores em Reais (ex.: `R$ 5.xx`).

#### Regras de Negócio (RN)
- **RN-DSH-01 (Oráculo de Consistência Contábil):** No objeto `summary`, o valor de `balance` deve ser exatamente igual a `total_income - total_expense`. A soma dos valores dos 12 meses em `monthly_evolution` deve equivaler exatamente a `total_income` e `total_expense` do resumo anual.
- **RN-DSH-02 (Ano Corrente como Padrão):** Se o parâmetro `?year=` for omitido ou inválido na requisição ao backend, o sistema deve assumir automaticamente o ano corrente (`timezone.now().year`).
- **RN-DSH-03 (Fallback de Cotações Externas):** Caso a API externa de cotações (`awesomeapi.com.br`) falhe ou atinja limite de requisições, o sistema deve aplicar valores de contingência pré-definidos (USD = 5.00, EUR = 5.40, data = 'Indisponível') sem interromper a renderização do dashboard.

#### Restrições Técnicas (RT)
- **RT-DSH-01 (Agregação no Banco de Dados):** O backend deve realizar as somas e agrupamentos no nível do banco via funções de agregação do ORM (`Sum`, `values`, `annotate`), evitando carregar e somar listas inteiras de objetos Python na memória.

---

### 6.5. Módulo 5: Customização de Usuário e Internacionalização (CFG)

#### Requisitos Funcionais (RF)
- **RF-CFG-01 (Alternância de Modo Claro e Escuro):** O usuário deve poder alternar entre o Modo Claro e o Modo Escuro na página `/settings`.
  - *Ação:* Clicar no botão toggle de Dark Mode.
  - *Pós-condições:* Valor booleano salvo no `localStorage` sob a chave `darkMode`; classe `dark` adicionada ou removida do elemento raiz `<html>` e da tag `<body>`.
  - *Oráculo de Teste:* Quando ativado, `document.documentElement.classList.contains('dark') === true` e o estilo de cores adota temas escuros do Tailwind.
- **RF-CFG-02 (Personalização de Paleta de Cores):** O usuário deve poder escolher entre três paletas visuais para a aplicação: Padrão (`DEFAULT`), Lavanda (`LAVENDER`) e Verde (`GREEN`).
  - *Ação:* Clicar em um dos três botões de paleta em `/settings`.
  - *Pós-condições:* Chave `palette` salva no `localStorage`; classes `palette-lavender` ou `palette-green` aplicadas ao elemento raiz `<html>`.
  - *Oráculo de Teste:* Selecionar "Lavanda" adiciona `palette-lavender` à tag HTML; a cor de destaque da marca (`brand`) assume tons violetas.
- **RF-CFG-03 (Seleção de Moeda Principal):** O sistema deve permitir que o usuário defina sua moeda de exibição favorita entre Real Brasileiro (`BRL`), Dólar Americano (`USD`) ou Euro Europeu (`EUR`).
  - *Ação:* Selecionar a moeda no dropdown de configurações.
  - *Pós-condições:* Chave `currency` salva no `localStorage`.
  - *Oráculo de Teste:* Todos os valores monetários na aplicação (tabela, cards de resumo, formulário e dashboard) passam a ser formatados com o símbolo monetário correspondente (`R$`, `$`, `€`).
- **RF-CFG-04 (Alternância Dinâmica de Idioma):** O sistema deve oferecer internacionalização completa entre Português (`pt-BR`) e Inglês (`en-US`).
  - *Ação:* Selecionar o idioma no dropdown de configurações.
  - *Pós-condições:* Chave `language` salva no `localStorage`; `i18n.changeLanguage(language)` acionado; atributo `lang` da tag HTML atualizado.
  - *Oráculo de Teste:* Todos os textos da interface (menus, títulos, botões, modais) alternam imediatamente entre Português e Inglês sem recarregar a página.
- **RF-CFG-05 (Persistência das Preferências Locais):** Ao recarregar ou reabrir o navegador, as configurações de tema, paleta, idioma e moeda salvas anteriormente devem ser restauradas automaticamente.
  - *Oráculo de Teste:* Após reload da página, os valores no `localStorage` são lidos e aplicados antes da renderização final.

#### Regras de Negócio (RN)
- **RN-CFG-01 (Valores Padrão de Inicialização):** Caso o usuário acesse a aplicação pela primeira vez sem dados prévios em armazenamento local, o sistema deve adotar: Modo Claro (`darkMode = false`), Paleta Padrão (`DEFAULT`), Moeda Real (`BRL`) e Idioma Português (`pt-BR`).
- **RN-CFG-02 (Formatação Numérica Sensível ao Locale):** A formatação de valores monetários deve utilizar a API nativa `Intl.NumberFormat` parametrizada pela moeda selecionada no contexto do usuário.

#### Restrições Técnicas (RT)
- **RT-CFG-01 (Armazenamento Client-Side):** As preferências visuais e regionais devem ser gerenciadas via `localStorage` e React Context API (`useSettings`), eliminando requisições adicionais de leitura ao backend.

---

### 6.6. Módulo 6: Gestão de Cartões de Crédito e Faturas (CRD)

#### Requisitos Funcionais (RF)
- **RF-CRD-01 (Criação de Fatura de Cartão):** O sistema deve permitir que o usuário crie uma nova fatura de cartão de crédito fornecendo descrição identificadora e data de vencimento.
  - *Pré-condições:* Usuário autenticado com papel `STANDARD` ou `ADMIN`.
  - *Ação:* Envio de requisição `POST /api/credit-cards/invoices/` com payload contendo `description` e `due_date`.
  - *Pós-condições:* Fatura persistida no banco vinculada ao usuário logado com `is_paid = false`.
  - *Oráculo de Teste:* Status HTTP `201 Created`; objeto retornado contém `id`, `description`, `due_date`, `is_paid = false`, `total_amount = 0.0` e array vazio `transactions = []`.
- **RF-CRD-02 (Listagem de Faturas com Resumo e Total Acumulado):** O sistema deve listar todas as faturas do usuário autenticado, ordenadas de forma decrescente pela data de vencimento, com seus respectivos totais calculados e status de liquidação.
  - *Pré-condições:* Usuário autenticado.
  - *Ação:* Requisição `GET /api/credit-cards/invoices/` ou navegação até a rota `/credit-cards`.
  - *Pós-condições:* Renderização dos cartões de fatura exibindo título, data de vencimento formatada, badge de status (Pendente ou Pago) e valor total acumulado.
  - *Oráculo de Teste:* Status HTTP `200 OK`; cada item possui campo `total_amount` equivalente à soma exata das transações vinculadas; faturas pertencentes a outros usuários não são retornadas.
- **RF-CRD-03 (Alternância de Status de Liquidação da Fatura):** O sistema deve permitir alternar o status de pagamento da fatura entre "Pendente" e "Pago" com um único clique.
  - *Pré-condições:* Fatura existente pertencente ao usuário.
  - *Ação:* Envio de requisição `PATCH /api/credit-cards/invoices/<id>/` com `{"is_paid": true}` ou `{"is_paid": false}`.
  - *Pós-condições:* Campo `is_paid` atualizado no banco; interface atualiza visualmente o badge (`Pago` em verde ou `Pendente` em amarelo) e o texto do botão de ação.
  - *Oráculo de Teste:* Status HTTP `200 OK`; resposta reflete o novo valor booleano de `is_paid`.
- **RF-CRD-04 (Exclusão de Fatura de Cartão):** O sistema deve permitir a remoção definitiva de uma fatura, excluindo em cascata todos os gastos atrelados a ela.
  - *Pré-condições:* Fatura existente pertencente ao usuário.
  - *Ação:* Envio de requisição `DELETE /api/credit-cards/invoices/<id>/`.
  - *Pós-condições:* Registro da fatura e seus gastos associados removidos do banco.
  - *Oráculo de Teste:* Status HTTP `204 No Content`; tentativa subsequente de acesso retorna `404 Not Found`.
- **RF-CRD-05 (Lançamento de Gastos na Fatura):** O sistema deve permitir que o usuário adicione gastos individuais a uma fatura, informando descrição, valor, categoria e data da compra.
  - *Pré-condições:* Fatura criada e acessada na rota `/credit-cards/invoice/:id`.
  - *Ação:* Envio de requisição `POST /api/credit-cards/transactions/` com payload `{ "invoice": "<id>", "description": "...", "amount": 0.00, "category": "...", "date": "YYYY-MM-DD" }`.
  - *Pós-condições:* Gasto persistido; total acumulado da fatura atualizado imediatamente na interface e na API.
  - *Oráculo de Teste:* Status HTTP `201 Created`; o valor do cabeçalho da fatura e do card na listagem incrementa exatamente no montante do gasto adicionado.
- **RF-CRD-06 (Edição e Exclusão de Gastos de Cartão):** O sistema deve permitir a modificação dos dados de um gasto ou sua exclusão definitiva de dentro da fatura.
  - *Pré-condições:* Gasto existente em fatura do usuário logado.
  - *Ação:* Requisição `PATCH /api/credit-cards/transactions/<id>/` para edição ou `DELETE /api/credit-cards/transactions/<id>/` para exclusão.
  - *Pós-condições:* Registro atualizado ou removido; total da fatura recalculado determinística e reativamente.
  - *Oráculo de Teste:* `200 OK` na edição e `204 No Content` na exclusão; linha correspondente na tabela é atualizada ou removida.
- **RF-CRD-07 (Apropriação Contábil no Dashboard por Regime de Vencimento):** O sistema deve consolidar o total de despesas de cartões de crédito no Dashboard anual e mensal de acordo com a data de vencimento da fatura (`invoice__due_date`), e não pela data em que as compras individuais foram efetuadas.
  - *Pré-condições:* Usuário autenticado acessando `/dashboard` com faturas com vencimento no ano consultado.
  - *Ação:* Requisição `GET /api/dashboard/?year=YYYY`.
  - *Pós-condições:* 
    1. O somatório de todas as faturas do ano é adicionado ao `total_expense` anual e subtraído do `balance`.
    2. O montante de cada fatura é somado à despesa do mês correspondente ao seu vencimento (`due_date__month`) na série temporal `monthly_evolution`.
    3. Caso existam gastos com cartão no ano, a categoria `"Cartão de Crédito"` é incluída na lista `category_distribution` com o total anual correspondente.
  - *Oráculo de Teste:* Status HTTP `200 OK`; resposta contém `category_distribution` incluindo `{"category": "Cartão de Crédito", "amount": <total>}` e evolução mensal reflete o gasto no mês do vencimento.

#### Regras de Negócio (RN)
- **RN-CRD-01 (Isolamento Estrito de Faturas e Gastos - Multi-tenancy):** Uma fatura e suas transações vinculadas pertencem exclusivamente ao usuário que as criou. Nenhuma requisição direta por ID de outro usuário deve ser autorizada (`404 Not Found` no ViewSet).
- **RN-CRD-02 (Regime de Competência Financeira por Vencimento / Regra $M+1$):** Compras com cartão não debitam o caixa operacional na data do evento de consumo. O impacto financeiro no balanço e relatórios orçamentários do usuário é diferido para a competência da data de vencimento (`due_date`).
- **RN-CRD-03 (Recálculo Determinístico do Total da Fatura):** O valor `total_amount` retornado pela fatura deve ser calculado como a soma exata $\sum \text{amount}$ de suas transações associadas (`card_transactions`), garantindo consistência com duas casas decimais.
- **RN-CRD-04 (Independência de Liquidação e Novos Lançamentos):** O status `is_paid = true` funciona como controle visual e operacional do usuário, não bloqueando a inserção ou edição de novos lançamentos na fatura caso haja lançamentos tardios.

#### Restrições Técnicas (RT)
- **RT-CRD-01 (Integridade Referencial com Cascade Delete):** A entidade `CreditCardTransaction` deve possuir chave estrangeira para `CreditCardInvoice` com cláusula `on_delete=models.CASCADE`. A entidade `CreditCardInvoice` deve possuir chave estrangeira para `auth_user` também com `models.CASCADE`.
- **RT-CRD-02 (Validação e Precisão Decimal):** Os valores monetários dos lançamentos de cartão devem respeitar precisão decimal exata (`DecimalField(max_digits=10, decimal_places=2)`) no backend e máscara de moeda brasileira no frontend.

---

### 6.7. Módulo 7: Recepção, Navegação e Homepage (HOM)

#### Requisitos Funcionais (RF)
- **RF-HOM-01 (Homepage como Rota de Entrada Pós-Autenticação):** Ao concluir a autenticação com sucesso, qualquer usuário com papel ativo (`STANDARD` ou `ADMIN`) deve ser direcionado para a rota raiz `/`, que passa a renderizar exclusivamente a Homepage de recepção do sistema.
  - *Pré-condições:* Usuário autenticado com `role != 'UNASSIGNED'`.
  - *Ação:* Navegação inicial ou redirecionamento pós-login para `/`.
  - *Pós-condições:* Renderização da Homepage de boas-vindas contendo catálogo visual de funcionalidades.
  - *Oráculo de Teste:* Rota atual é `/`; cabeçalho de boas-vindas com nome do usuário e catálogo de cards funcionais visíveis.
- **RF-HOM-02 (Recepção e Catálogo Customizado por Papel RBAC):** O catálogo de funcionalidades na Homepage deve adaptar-se estritamente ao nível de permissão do usuário autenticado.
  - *Pré-condições:* Usuário autenticado.
  - *Ação:* Renderização da tela `/`.
  - *Pós-condições (STANDARD):* Renderiza exatamente 4 cards operacionais: Relatório (`/dashboard`), Transações (`/transactions`), Cartões de Crédito (`/credit-cards`) e Configurações (`/settings`). O card de Usuários (`/users`) é omitido do DOM.
  - *Pós-condições (ADMIN):* Renderiza os 4 cards operacionais padrão mais o card administrativo em destaque de Gestão de Usuários (`/users`).
  - *Oráculo de Teste:* Se `role == 'STANDARD'`, `[data-testid="card-users"]` não existe. Se `role == 'ADMIN'`, `[data-testid="card-users"]` é visível e interativo.
- **RF-HOM-03 (Navegação Reativa por Cards da Homepage):** Cada card renderizado na Homepage deve funcionar como elemento interativo que conduz o usuário de forma imediata à rota correspondente.
  - *Pré-condições:* Usuário na Homepage `/`.
  - *Ação:* Clique em qualquer card de funcionalidade.
  - *Pós-condições:* Roteamento para a URL de destino e ativação do item correspondente no menu lateral.
  - *Oráculo de Teste:* A URL do navegador transiciona para o destino esperado sem falhas ou loops de redirecionamento.
- **RF-HOM-04 (Ordenação Estrita do Menu Lateral de Navegação):** O menu lateral (Sidebar) deve apresentar obrigatoriamente a seguinte ordenação top-down de itens de navegação:
  1. `Página Inicial` (`/`)
  2. `Relatório` (`/dashboard`)
  3. `Transações` (`/transactions`)
  4. `Cartões de crédito` (`/credit-cards`)
  5. `Usuários` (`/users` - condicional: visível apenas para `ADMIN`)
  6. `Configurações` (`/settings`)
  - *Pré-condições:* Usuário autenticado com componente `Layout` renderizado.
  - *Ação:* Renderização dos itens de navegação na Sidebar (`nav`).
  - *Oráculo de Teste:* A ordem dos rótulos dos elementos `a` dentro de `nav` coincide exatamente com a sequência canônica.

#### Regras de Negócio (RN)
- **RN-HOM-01 (Isolamento de Visibilidade e Proteção Administrativa):** Usuários do perfil `STANDARD` jamais devem ter visibilidade de atalhos, cards ou menus que direcionem para `/users`, reforçando a barreira visual complementar à regra `RN-USR-02`.
- **RN-HOM-02 (Padronização da Rota de Lançamentos Financeiros):** A gestão operacional de receitas e despesas passa a ser acessível canonicamente pela rota dedicada `/transactions`, reservando a raiz `/` para a recepção da Homepage.
- **RN-HOM-03 (Previsibilidade e Consistência da Navegação):** A sequência do menu lateral deve permanecer idêntica em todas as páginas da aplicação, em modo desktop e em dispositivos móveis, sem variações dinâmicas de ordem entre sessões.

#### Restrições Técnicas (RT)
- **RT-HOM-01 (Componentização Desacoplada da Homepage):** A Homepage deve ser implementada em componente dedicado (`src/pages/Home.tsx`), desacoplada da lógica interna de listagem de transações (`Transactions.tsx`).
- **RT-HOM-02 (Array Centralizado de Navegação):** O array `navItems` no `Layout.tsx` deve centralizar a definição e a ordem dos itens de menu, aplicando a filtragem condicional do item `/users` via validação da role sem alterar a precedência dos demais itens.

---

## 7. Matriz de Rastreabilidade e Seletores Semânticos para Agentes de Teste

A tabela abaixo correlaciona os requisitos funcionais aos seletores semânticos canônicos (`data-testid`), rotas, componentes correspondentes e estratégias resilientes para Playwright/MCP, servindo como base para geração de scripts e auto-reparo (*self-healing*) por agentes autônomos:

| ID Requisito | Rota / Tela | Componente React | Seletor Semântico / Estratégia Canônica | Endpoint Backend Associado |
| :--- | :--- | :--- | :--- | :--- |
| **RF-AUT-01** | `/login` | `Login.tsx` | `[data-testid="google-login-wrapper"]` | `POST /api/auth/google/` |
| **RF-AUT-05** | Global | `Header.tsx` | `button[title="Sair"], button[title="Logout"]` / `getByRole('button', { name: /sair\|logout/i })` | — |
| **RF-USR-01** | `/waiting` | `Waiting.tsx` | Texto semântico `"Status: Pendente"` / `"Aguardando aprovação"` | `GET /api/transactions/` (retorna 403) |
| **RF-USR-02** | `/users` | `Users.tsx` | Linhas da listagem: `table tbody tr` | `GET /api/users/` |
| **RF-USR-03** | `/users` | `Users.tsx` | `select` de papel na linha (`window.confirm` tratado via `page.on('dialog')`) | `PATCH /api/users/<id>/` |
| **RF-USR-04** | `/users` | `Users.tsx` | Botão `Excluir` na linha (`window.confirm` tratado via `page.on('dialog')`) | `DELETE /api/users/<id>/` |
| **RF-TRN-01** | `/transactions` | `Transactions.tsx` | `[data-testid="btn-new-transaction"]` | `POST /api/transactions/` |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="transaction-form"]` | `POST /api/transactions/` |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="input-description"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="input-amount"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="input-date"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="select-category"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="select-subcategory"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="radio-income"]` / `[data-testid="radio-expense"]` | — |
| **RF-TRN-01** | Modal | `TransactionForm.tsx` | `[data-testid="submit-button"]` | `POST /api/transactions/` |
| **RF-TRN-02** | `/transactions` | `TransactionTable.tsx` | Linhas da tabela / lista de transações | `GET /api/transactions/` |
| **RF-TRN-03** | `/transactions` | `TransactionTable.tsx` | Botão `Editar` na linha da transação | `PUT /api/transactions/<id>/` |
| **RF-TRN-04** | `/transactions` | `TransactionTable.tsx` | Botão `Excluir` na linha da transação | `DELETE /api/transactions/<id>/` |
| **RF-TRN-04** | Modal | `ConfirmModal.tsx` | `[data-testid="btn-accept-confirm"]` | `DELETE /api/transactions/<id>/` |
| **RF-TRN-05** | `/transactions` | `Summary.tsx` | `[data-testid="summary-income"]` | — |
| **RF-TRN-05** | `/transactions` | `Summary.tsx` | `[data-testid="summary-expense"]` | — |
| **RF-TRN-05** | `/transactions` | `Summary.tsx` | `[data-testid="summary-total"]` | — |
| **RF-TRN-06** | `/transactions` | `Transactions.tsx` | `[data-testid="btn-open-filters"]` | — |
| **RF-TRN-06** | Modal | `TransactionFilters.tsx` | `[data-testid="filter-type"]` | — |
| **RF-TRN-06** | Modal | `TransactionFilters.tsx` | `[data-testid="filter-year"]` | — |
| **RF-TRN-06** | Modal | `TransactionFilters.tsx` | `[data-testid="filter-category"]` | — |
| **RF-TRN-06** | Modal | `TransactionFilters.tsx` | `[data-testid="filter-subcategory"]` | — |
| **RF-TRN-06** | Modal | `Transactions.tsx` | `[data-testid="btn-apply-filters"]` / `[data-testid="btn-clear-filters"]` | — |
| **RF-TRN-07** | `/transactions` | `Transactions.tsx` | `[data-testid="search-input"]` | — |
| **RF-DSH-01** | `/dashboard`| `Dashboard.tsx` | Cards de resumo contábil e gráficos anuais | `GET /api/dashboard/?year=YYYY` |
| **RF-CFG-01** | `/settings` | `Settings.tsx` | Botão Dark Mode: `button:has-text("SOL"), button:has-text("LUA")` | — |
| **RF-CFG-03** | `/settings` | `Settings.tsx` | Select `#currency` | — |
| **RF-CFG-04** | `/settings` | `Settings.tsx` | Select `#language` | — |
| **RF-CRD-01** | `/credit-cards` | `CreditCardPage.tsx` | `[data-testid="btn-new-invoice"]` | `POST /api/credit-cards/invoices/` |
| **RF-CRD-02** | `/credit-cards` | `CreditCardPage.tsx` | `[data-testid="invoice-card"]` / `[data-testid="invoice-total"]` | `GET /api/credit-cards/invoices/` |
| **RF-CRD-03** | `/credit-cards` | `CreditCardPage.tsx` | `[data-testid="btn-toggle-payment"]` | `PATCH /api/credit-cards/invoices/<id>/` |
| **RF-CRD-04** | `/credit-cards` | `CreditCardPage.tsx` | `[data-testid="btn-delete-invoice"]` | `DELETE /api/credit-cards/invoices/<id>/` |
| **RF-CRD-05** | `/credit-cards/invoice/:id` | `InvoiceDetailPage.tsx` | `[data-testid="btn-new-card-expense"]` | `POST /api/credit-cards/transactions/` |
| **RF-CRD-06** | `/credit-cards/invoice/:id` | `InvoiceDetailPage.tsx` | `[data-testid="btn-edit-expense"]` / `[data-testid="btn-delete-expense"]` | `PATCH\|DELETE /api/credit-cards/transactions/<id>/` |
| **RF-CRD-07** | `/dashboard` | `Dashboard.tsx` | `[data-testid="card-category-credit-card"]` | `GET /api/dashboard/?year=YYYY` |
| **RF-HOM-01** | `/` | `Home.tsx` | `[data-testid="welcome-heading"]` | — |
| **RF-HOM-02** | `/` | `Home.tsx` | `[data-testid="user-role-badge"]` / `[data-testid="card-users"]` | — |
| **RF-HOM-03** | `/` | `Home.tsx` | `[data-testid="card-dashboard"]`, `[data-testid="card-transactions"]`, `[data-testid="card-credit-cards"]`, `[data-testid="card-settings"]` | — |
| **RF-HOM-04** | Global | `Layout.tsx` | `nav a` (ordem sequencial de 5 itens para STANDARD e 6 para ADMIN) | — |

---

## 8. Mapeamento de Estados e Transições Lógicas (Base para STRIPS/Prolog)

Para subsidiar o raciocínio formal do **Agente Planejador Simbólico (Prolog / STRIPS)**, as principais transições de estado do sistema são formalizadas a seguir:

### 8.1. Operador: `autenticar_google(Email, Credencial)`
- **Pré-condições:** `[desconectado, credencial_valida(Credencial), email_credencial(Credencial, Email)]`
- **Adições:** `[autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email), usuario_registrado(Email), papel(Email, unassigned)]`
- **Remoções:** `[desconectado]`

### 8.2. Operador: `alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel)`
- **Pré-condições:** `[autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAntigo)]`
- **Adições:** `[papel(Alvo, NovoPapel), permissao_operacional(Alvo), tela_ativa(Alvo, homepage)]`
- **Remoções:** `[papel(Alvo, PapelAntigo)]`

### 8.3. Operador: `criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data)`
- **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)]`
- **Adições:** `[transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data), resumo_desatualizado(Usuario)]`
- **Remoções:** `[]`

### 8.4. Operador: `excluir_transacao(Usuario, Id)`
- **Pré-condições:** `[autenticado(Usuario), transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]`
- **Adições:** `[transacao_removida(Id, Usuario), resumo_desatualizado(Usuario)]`
- **Remoções:** `[transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]`

### 8.5. Operador: `criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento)`
- **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), dados_fatura_validos(Desc, Vencimento)]`
- **Adições:** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0), total_faturas_desatualizado(Usuario)]`
- **Remoções:** `[]`

### 8.6. Operador: `lancar_gasto_cartao(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data)`
- **Pré-condições:** `[autenticado(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), dados_gasto_cartao_validos(Desc, Valor, Cat, Data)]`
- **Adições:** `[gasto_cartao(GastoId, FaturaId, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo)]`
- **Remoções:** `[fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]`

### 8.7. Operador: `alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus)`
- **Pré-condições:** `[autenticado(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]`
- **Adições:** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)]`
- **Remoções:** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]`

### 8.8. Operador: `excluir_fatura_cartao(Usuario, FaturaId)`
- **Pré-condições:** `[autenticado(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]`
- **Adições:** `[fatura_removida(FaturaId, Usuario), total_faturas_desatualizado(Usuario)]`
- **Remoções:** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]`

### 8.9. Operador: `acessar_homepage(Usuario, Papel)`
- **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), papel_usuario(Usuario, Papel)]`
- **Adições:** `[tela_ativa(Usuario, homepage), saudacao_exibida(Usuario), cards_funcionais_visiveis(Usuario, Papel), atalho_disponivel(Usuario, dashboard), atalho_disponivel(Usuario, transacoes), atalho_disponivel(Usuario, cartoes_credito), atalho_disponivel(Usuario, configuracoes)]`
- **Remoções:** `[tela_ativa(Usuario, TelaAnterior)]`

### 8.10. Operador: `navegar_menu_lateral(Usuario, Origem, Destino)`
- **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, Origem), item_menu_autorizado(Usuario, Destino)]`
- **Adições:** `[tela_ativa(Usuario, Destino), item_menu_ativo(Destino)]`
- **Remoções:** `[tela_ativa(Usuario, Origem), item_menu_ativo(Origem)]`