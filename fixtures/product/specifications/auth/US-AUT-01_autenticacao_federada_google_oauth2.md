# História de Uso: US-AUT-01 - Autenticação Federada via Google OAuth2

## 1. Metadados
- **Módulo:** Módulo 1 - Autenticação Federada e Controle de Sessão (AUT)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-AUT-01`, `RF-AUT-02`, `RN-AUT-01`, `RN-AUT-02`

## 2. Descrição Funcional
> **COMO UM** Usuário novo ou recorrente do MonetizAI  
> **EU QUERO** Autenticar-me utilizando minha conta do Google através de um único clique  
> **PARA QUE** Eu acesse o sistema com agilidade e segurança sem necessidade de memorizar credenciais adicionais.

## 3. Critérios de Aceitação
1. **Cenário 1: Autenticação bem-sucedida de usuário já registrado**
   - **Dado que** o usuário está na tela de login `/login`,
   - **Quando** o usuário completa o fluxo de login com sucesso no componente do Google OAuth2,
   - **Então** o sistema deve enviar a credencial (`credential`) para o endpoint `POST /api/auth/google/`,
   - **E** receber os tokens JWT (`access` e `refresh`) e as informações de perfil (`email`, `name`, `picture`, `role`),
   - **E** armazenar os tokens e dados de sessão no `localStorage`,
   - **E** redirecionar o usuário com papel `STANDARD` ou `ADMIN` para a tela principal `/`.

2. **Cenário 2: Primeiro acesso de novo usuário (Criação Sob Demanda)**
   - **Dado que** um novo usuário autentica com credencial válida do Google com um email inexistente no banco,
   - **Quando** a API processa a credencial em `POST /api/auth/google/`,
   - **Então** um novo registro na tabela `auth_user` deve ser criado com `username=email`,
   - **E** um novo registro `Profile` deve ser gerado automaticamente pelo sinal Django com `role = 'UNASSIGNED'`,
   - **E** o usuário deve receber o payload de autenticação com `role: "UNASSIGNED"`.

3. **Cenário 3: Rejeição de credencial inválida ou expirada**
   - **Dado que** a credencial informada é inválida, forjada ou expirou,
   - **Quando** o backend tenta validar o token com o serviço do Google,
   - **Então** a API deve responder com status HTTP `401 Unauthorized` e mensagem `{"error": "Token do Google inválido ou expirado"}`,
   - **E** o frontend deve exibir alerta de falha de autenticação sem salvar nenhum token no `localStorage`.

## 4. Passos de Teste (Setup Inicial)
1. Iniciar o navegador e navegar para a rota `/login`.
2. Verificar se o container de autenticação social `[data-testid="google-login-wrapper"]` está visível e habilitado.
3. Simular o evento de sucesso de autenticação injetando um token `credential` válido de teste.
4. Validar chamada de rede `POST /api/auth/google/` com código de retorno HTTP `200 OK`.
5. Verificar se `localStorage.getItem('accessToken')` e `localStorage.getItem('refreshToken')` não são nulos.
6. Assegurar que a rota ativa no navegador mudou para `/` (ou `/waiting` se papel for `UNASSIGNED`).
