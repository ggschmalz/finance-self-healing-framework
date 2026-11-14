# História de Uso: US-TRN-03 - Atualização de Lançamento Financeiro

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-03`, `RF-TRN-08`, `RN-TRN-02`

## 2. Descrição Funcional
> **COMO UM** Usuário proprietário de uma transação  
> **EU QUERO** Modificar os dados de um lançamento prévio através de um formulário de edição pré-populado  
> **PARA QUE** Eu possa corrigir equívocos de digitação ou atualizar valores renegociados.

## 3. Critérios de Aceitação
1. **Cenário 1: Abertura e pré-carregamento do formulário de edição**
   - **Dado que** o usuário visualiza uma transação na tabela,
   - **Quando** ele clica no botão "Editar" da respectiva linha,
   - **Então** o modal deve abrir com o título "Modificar Registro",
   - **E** todos os campos do formulário devem ser pré-populados com os dados atuais da transação,
   - **E** o botão principal deve exibir o texto "Atualizar".

2. **Cenário 2: Atualização e persistência com sucesso**
   - **Dado que** o usuário alterou a descrição para "Supermercado Semanal" e o valor para "320,00",
   - **Quando** ele clica em "Atualizar",
   - **Então** o sistema deve disparar `PUT /api/transactions/<id>/` com os dados atualizados,
   - **E** a API deve responder com status HTTP `200 OK`,
   - **E** a tabela e os cartões de resumo devem refletir instantaneamente os novos valores.

3. **Cenário 3: Tentativa de alteração cruzada bloqueada**
   - **Dado que** um usuário tenta enviar uma requisição `PUT /api/transactions/<id>/` para o ID de uma transação de outro usuário,
   - **Então** a API deve retornar status HTTP `404 Not Found`, impedindo qualquer adulteração.

## 4. Passos de Teste (Setup Inicial)
1. Identificar na tabela de transações um registro existente.
2. Clicar no botão `Editar` na linha do registro.
3. Verificar abertura do modal com os campos preenchidos.
4. Alterar a descrição no campo `[data-testid="input-description"]` para `"Aluguel Ajustado"`.
5. Clicar no botão `[data-testid="submit-button"]`.
6. Validar envio de `PUT /api/transactions/<id>/` com resposta HTTP `200 OK`.
7. Certificar que a descrição exibida na linha correspondente da tabela foi atualizada para `"Aluguel Ajustado"`.
