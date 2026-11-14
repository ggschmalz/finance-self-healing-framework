# História de Uso: US-CRD-06 - Gestão de Itens da Fatura (Edição e Remoção)

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-06`, `RN-CRD-03`

## 2. Descrição Funcional
> **COMO UM** Usuário com lançamentos efetuados na fatura  
> **EU QUERO** Modificar dados de um lançamento prévio ou excluí-lo individualmente  
> **PARA QUE** Eu corrija digitações incorretas ou compras canceladas, mantendo o total da fatura perfeitamente alinhado.

## 3. Critérios de Aceitação
1. **Cenário 1: Edição de gasto existente e recálculo do total**
   - **Dado que** uma fatura possui um gasto de R$ 100,00 com descrição "Supermercado A",
   - **Quando** o usuário clica no botão de edição (ícone de lápis) da linha correspondente,
   - **E** o modal abre com o título "Editar Gasto" e os campos pré-carregados,
   - **E** o usuário altera o valor para "120,00" e clica em "Salvar Gasto",
   - **Então** o sistema deve disparar `PATCH /api/credit-cards/transactions/<id>/` com payload `{ "amount": 120.0 }`,
   - **E** a API deve responder com status HTTP `200 OK`,
   - **E** a tabela deve exibir o novo valor de R$ 120,00,
   - **E** o cabeçalho com o total da fatura deve refletir o acréscimo de R$ 20,00.

2. **Cenário 2: Exclusão individual de gasto e decréscimo imediato do total**
   - **Dado que** uma fatura possui dois gastos de R$ 100,00 e R$ 50,00 (Total: R$ 150,00),
   - **Quando** o usuário clica no botão de exclusão (ícone de lixeira) do gasto de R$ 50,00,
   - **Então** o sistema deve disparar `DELETE /api/credit-cards/transactions/<id>/`,
   - **E** a API deve responder com status HTTP `204 No Content`,
   - **E** a linha correspondente ao gasto de R$ 50,00 deve sumir da tabela,
   - **E** o cabeçalho de valor total da fatura deve atualizar imediatamente para R$ 100,00.

3. **Cenário 3: Bloqueio de adulteração cruzada de transações de cartão**
   - **Dado que** o Usuário A tenta enviar requisição `PATCH` ou `DELETE` para o ID de um gasto pertencente ao Usuário B,
   - **Então** a API deve responder com status HTTP `404 Not Found`, impedindo qualquer adulteração de inquilinos cruzados.

## 4. Passos de Teste (Setup Inicial)
1. Navegar até a tela de detalhes de uma fatura que contenha ao menos uma compra.
2. Identificar a linha do gasto na tabela.
3. Clicar no botão de edição `[data-testid="btn-edit-expense"]` da linha.
4. Alterar a descrição para `"Compra Alterada"` e o valor monetário.
5. Clicar em `"Salvar Gasto"`.
6. Validar status `200 OK` e conferir a atualização do texto e do total da fatura.
7. Clicar no botão de exclusão `[data-testid="btn-delete-expense"]` da respectiva linha.
8. Validar status `204 No Content` e conferir que o item foi removido da listagem.
