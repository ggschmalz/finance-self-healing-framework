# História de Uso: US-USR-02 - Gestão Administrativa de Contas e Papéis

## 1. Metadados
- **Módulo:** Módulo 2 - Gestão de Acesso Baseada em Funções (RBAC) e Administração (USR)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-USR-02`, `RF-USR-03`, `RN-USR-02`

## 2. Descrição Funcional
> **COMO UM** Administrador da plataforma (`ADMIN`)  
> **EU QUERO** Consultar todos os usuários registrados e alterar suas funções no sistema  
> **PARA QUE** Eu possa aprovar novos membros, conceder privilégios ou revogar acessos conforme as políticas de segurança.

## 3. Critérios de Aceitação
1. **Cenário 1: Visualização da listagem de usuários por administrador**
   - **Dado que** o usuário logado possui papel `ADMIN`,
   - **Quando** ele acessa a página `/users`,
   - **Então** o sistema deve disparar `GET /api/users/` e renderizar a tabela com todos os usuários cadastrados,
   - **E** exibir as colunas Nome, Email, Função e Data de Registro.

2. **Cenário 2: Alteração de papel de usuário (Ex.: UNASSIGNED para STANDARD)**
   - **Dado que** o administrador visualiza um usuário com função "Pendente" (`UNASSIGNED`),
   - **Quando** o administrador seleciona a opção "Padrão" (`STANDARD`) no dropdown de função da linha,
   - **E** confirma o diálogo de segurança,
   - **Então** o frontend deve enviar uma requisição `PATCH /api/users/<id>/` com `{"role": "STANDARD"}`,
   - **E** a API deve responder com status HTTP `200 OK`,
   - **E** o papel deve ser atualizado no banco de dados e refletido imediatamente na interface.

3. **Cenário 3: Bloqueio de acesso para usuários não administradores**
   - **Dado que** um usuário com papel `STANDARD` tenta acessar a rota `/users` ou disparar `GET /api/users/`,
   - **Então** o frontend deve redirecioná-lo para a tela `/`,
   - **E** a API backend deve retornar status HTTP `403 Forbidden`.

## 4. Passos de Teste (Setup Inicial)
1. Efetuar login com usuário detentor do papel `ADMIN`.
2. Clicar no link de navegação "Usuários" na barra lateral e verificar chegada em `/users`.
3. Validar chamada `GET /api/users/` com resposta HTTP `200 OK` e listagem de usuários.
4. Localizar usuário de teste na lista e alterar o valor do select de função para `STANDARD`.
5. Confirmar a mensagem de confirmação do navegador.
6. Validar envio do payload `PATCH /api/users/<id>/` com `{ "role": "STANDARD" }` e resposta HTTP `200 OK`.
7. Recarregar a página e certificar que o papel permaneceu persistido como `STANDARD`.
