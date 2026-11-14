# História de Uso: US-USR-03 - Exclusão Administrativa de Contas de Usuários

## 1. Metadados
- **Módulo:** Módulo 2 - Gestão de Acesso Baseada em Funções (RBAC) e Administração (USR)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-USR-04`, `RF-USR-05`, `RN-USR-03`

## 2. Descrição Funcional
> **COMO UM** Administrador da plataforma (`ADMIN`)  
> **EU QUERO** Remover permanentemente uma conta de usuário cadastrada  
> **PARA QUE** Eu possa expurgar usuários indevidos ou atender a solicitações de exclusão de dados.

## 3. Critérios de Aceitação
1. **Cenário 1: Exclusão confirmada de conta de usuário**
   - **Dado que** o administrador está na página `/users`,
   - **Quando** ele clica no botão "Excluir" correspondente a um usuário e confirma a ação,
   - **Então** o sistema deve disparar uma requisição `DELETE /api/users/<id>/`,
   - **E** a API deve responder com status HTTP `204 No Content`,
   - **E** o registro do usuário e seu perfil associado devem ser removidos do banco de dados,
   - **E** a linha do usuário deve desaparecer da tabela na interface.

2. **Cenário 2: Cancelamento da solicitação de exclusão**
   - **Dado que** o administrador clica no botão "Excluir" de um usuário,
   - **Quando** ele rejeita ou cancela o diálogo de confirmação,
   - **Então** nenhuma requisição HTTP `DELETE` deve ser enviada e o usuário deve permanecer intacto.

## 4. Passos de Teste (Setup Inicial)
1. Acessar `/users` autenticado como `ADMIN`.
2. Identificar um usuário de teste específico na listagem.
3. Clicar no botão `Excluir` da respectiva linha.
4. No diálogo nativo de confirmação do navegador (`window.confirm`), confirmar a operação (ex.: via `page.on('dialog', dialog => dialog.accept())` no Playwright).
5. Inspecionar requisição de rede: validar envio de `DELETE /api/users/<id>/` com resposta HTTP `204 No Content`.
6. Verificar que a linha do usuário foi removida do DOM e não é mais visível na tabela.
