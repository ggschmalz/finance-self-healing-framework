# História de Uso: US-USR-01 - Bloqueio Preventivo e Notificação de Usuário Pendente

## 1. Metadados
- **Módulo:** Módulo 2 - Gestão de Acesso Baseada em Funções (RBAC) e Administração (USR)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-USR-01`, `RN-USR-01`

## 2. Descrição Funcional
> **COMO UM** Novo usuário registrado cujo papel ainda é "Aguardando Atribuição" (`UNASSIGNED`)  
> **EU QUERO** Visualizar uma tela informativa explicando o status pendente da minha conta  
> **PARA QUE** Eu compreenda que preciso aguardar a liberação de acesso por um administrador da plataforma.

## 3. Critérios de Aceitação
1. **Cenário 1: Redirecionamento automático de usuário pendente para tela de espera**
   - **Dado que** o usuário efetuou login com sucesso e possui papel `UNASSIGNED`,
   - **Quando** ele tenta acessar a página inicial `/` ou qualquer rota privada operacional,
   - **Então** o componente `ProtectedRoute` deve redirecioná-lo compulsoriamente para `/waiting`.

2. **Cenário 2: Conteúdo informativo na tela de espera**
   - **Dado que** o usuário está na tela `/waiting`,
   - **Então** deve ser exibida saudação com seu primeiro nome,
   - **E** mensagem descritiva de status "Pendente" ("Aguardando Atribuição"),
   - **E** um botão funcional de Logout.

3. **Cenário 3: Bloqueio estrito no nível da API (Backend Enforcement)**
   - **Dado que** um usuário com papel `UNASSIGNED` envia requisição REST com token Bearer válido para `GET /api/transactions/` ou `GET /api/dashboard/`,
   - **Então** a permissão customizada `IsStandardOrAdmin` do DRF deve bloquear a requisição e responder com status HTTP `403 Forbidden`.

## 4. Passos de Teste (Setup Inicial)
1. Autenticar no sistema com usuário de perfil `UNASSIGNED`.
2. Validar que a URL navegada é automaticamente direcionada para `/waiting`.
3. Inspecionar a interface e confirmar que a frase "Status: Pendente" está visível.
4. Tentar navegar manualmente para a rota `/dashboard` e confirmar que o sistema retorna para `/waiting`.
5. Disparar chamada de API `GET /api/transactions/` com o token deste usuário e checar resposta HTTP `403 Forbidden`.
