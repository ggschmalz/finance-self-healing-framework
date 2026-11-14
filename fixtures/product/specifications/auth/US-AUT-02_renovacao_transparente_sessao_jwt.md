# História de Uso: US-AUT-02 - Renovação Transparente de Sessão JWT

## 1. Metadados
- **Módulo:** Módulo 1 - Autenticação Federada e Controle de Sessão (AUT)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-AUT-03`, `RF-AUT-04`, `RN-AUT-03`, `RN-AUT-04`

## 2. Descrição Funcional
> **COMO UM** Usuário autenticado com sessão em andamento  
> **EU QUERO** Que o sistema renove silenciosamente meu token de acesso expirado  
> **PARA QUE** Minhas operações e requisições não sejam interrompidas bruscamente enquanto eu utilizo a plataforma.

## 3. Critérios de Aceitação
1. **Cenário 1: Renovação transparente e reexecução de requisições pendentes**
   - **Dado que** o `accessToken` expirou, mas existe um `refreshToken` válido no `localStorage`,
   - **Quando** qualquer requisição protegida (ex.: `GET /api/transactions/`) responder com status HTTP `401 Unauthorized`,
   - **Então** o interceptor do Axios deve pausar a requisição e enfileirá-la,
   - **E** disparar automaticamente `POST /api/auth/token/refresh/` enviando o `refreshToken`,
   - **E** ao receber o novo `access token`, atualizar o `localStorage` e os cabeçalhos padrão,
   - **E** reprocessar a requisição original com sucesso, sem que o usuário perceba qualquer falha.

2. **Cenário 2: Expurgo de sessão quando o refresh token expirar**
   - **Dado que** tanto o `accessToken` quanto o `refreshToken` expiraram ou são inválidos,
   - **Quando** o interceptor tenta chamar `POST /api/auth/token/refresh/` e recebe HTTP `401`,
   - **Então** o sistema deve limpar as chaves `accessToken`, `refreshToken` e `user` do `localStorage`,
   - **E** forçar o redirecionamento imediato da aplicação para a rota `/login`.

## 4. Passos de Teste (Setup Inicial)
1. Definir no `localStorage` um `accessToken` propositalmente inválido ou expirado e um `refreshToken` válido.
2. Disparar uma ação que requisite a API, como navegar para `/` ou acionar `transactionService.getAll()`.
3. Interceptar o tráfego de rede e validar a sequência de chamadas:
   - Primeira chamada: `/api/transactions/` retorna HTTP `401`.
   - Chamada intermediária: `/api/auth/token/refresh/` retorna HTTP `200` com `{ "access": "<novo_token>" }`.
   - Segunda chamada (retry): `/api/transactions/` reexecutada com novo token no cabeçalho `Authorization: Bearer <novo_token>` retornando HTTP `200`.
4. Verificar se a interface renderizou a lista de transações com êxito sem deslogar o usuário.
