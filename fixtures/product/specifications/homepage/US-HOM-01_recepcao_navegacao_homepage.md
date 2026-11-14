# História de Uso: US-HOM-01 - Recepção e Navegação Centralizada na Homepage

## 1. Metadados
- **Módulo:** Módulo 7 - Recepção, Navegação e Homepage (HOM)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-HOM-01`, `RF-HOM-02`, `RF-HOM-03`, `RN-HOM-01`, `RN-HOM-02`

## 2. Descrição Funcional
> **COMO UM** Usuário autenticado no MonetizAI (seja do perfil Padrão ou Administrador)  
> **EU QUERO** Ser recepcionado por uma Homepage inicial com saudação amigável e um catálogo visual das funcionalidades disponíveis para o meu perfil  
> **PARA QUE** Eu tenha clareza das opções que posso utilizar, compreenda meu nível de acesso e navegue com agilidade para a área desejada do sistema.

## 3. Critérios de Aceitação
1. **Cenário 1: Recepção e saudação personalizada pós-login (Papel STANDARD)**
   - **Dado que** um usuário com papel `STANDARD` realiza login com sucesso ou navega para a URL raiz `/`,
   - **Quando** a Homepage é renderizada,
   - **Então** o sistema deve exibir uma saudação receptiva contendo o primeiro nome do usuário (ex.: `"Olá, Guilherme! O que você deseja fazer hoje?"`),
   - **E** deve exibir um badge indicando o tipo de perfil `"Usuário Padrão"`,
   - **E** a rota ativa no navegador deve ser `/`.

2. **Cenário 2: Exibição customizada de cards de funcionalidades para perfil STANDARD**
   - **Dado que** o usuário logado possui papel `STANDARD`,
   - **Quando** o grid de funcionalidades da Homepage é carregado,
   - **Então** devem ser renderizados exatamente 4 cards de acesso rápido:
     1. **Relatório** (direciona para `/dashboard` com ícone de gráfico e descrição sobre balanço anual e análises),
     2. **Transações** (direciona para `/transactions` com ícone financeiro e descrição sobre lançamentos de receitas e despesas),
     3. **Cartões de Crédito** (direciona para `/credit-cards` com ícone de cartão e descrição sobre faturas e compras),
     4. **Configurações** (direciona para `/settings` com ícone de engrenagem e descrição sobre idioma, tema e moeda),
   - **E** o card de **Gestão de Usuários** (`/users`) **NÃO** deve ser exibido nem renderizado no DOM.

3. **Cenário 3: Exibição customizada de cards de funcionalidades para perfil ADMIN**
   - **Dado que** o usuário logado possui papel `ADMIN`,
   - **Quando** a Homepage é renderizada na rota `/`,
   - **Então** o sistema deve exibir o badge de autoridade `"Administrador"`,
   - **E** deve renderizar os 4 cards operacionais padrão (**Relatório**, **Transações**, **Cartões de Crédito**, **Configurações**),
   - **E** deve renderizar em destaque o card de **Gestão de Usuários** (direciona para `/users` com ícone de usuários e descrição sobre controle de contas, aprovação e papéis).

4. **Cenário 4: Navegação reativa ao interagir com os cards da Homepage**
   - **Dado que** o usuário está na Homepage `/`,
   - **Quando** clica em qualquer um dos cards disponíveis (ex.: clica no card "Relatório"),
   - **Então** o sistema deve redirecionar imediatamente o usuário para a rota correspondente (`/dashboard`),
   - **E** o menu lateral deve sincronizar o item ativo para refletir a nova tela.

5. **Cenário 5: Proteção de acesso para usuário pendente (UNASSIGNED)**
   - **Dado que** o usuário autenticado possui `role: "UNASSIGNED"`,
   - **Quando** tenta acessar a Homepage `/`,
   - **Então** o sistema deve interceptar a navegação e forçar o redirecionamento para a tela `/waiting`, impedindo a visualização dos cards funcionais.

## 4. Passos de Teste (Setup Inicial)
1. Autenticar no sistema com usuário de perfil `STANDARD`.
2. Acessar a rota raiz `/`.
3. Validar se a mensagem de boas-vindas com o nome do usuário está visível em `[data-testid="welcome-heading"]`.
4. Validar se o badge de papel exibe `STANDARD` ou `Usuário Padrão` em `[data-testid="user-role-badge"]`.
5. Confirmar a presença dos cards `[data-testid="card-dashboard"]`, `[data-testid="card-transactions"]`, `[data-testid="card-credit-cards"]` e `[data-testid="card-settings"]`.
6. Assegurar que o elemento `[data-testid="card-users"]` não existe no DOM.
7. Clicar no card `[data-testid="card-transactions"]` e validar se a URL mudou para `/transactions`.
8. Fazer login com usuário `ADMIN` e verificar que `[data-testid="card-users"]` é renderizado e clicável, levando à rota `/users`.
