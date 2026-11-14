# História de Uso: US-TRN-01 - Cadastro de Nova Transação Financeira

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-01`, `RF-TRN-08`, `RN-TRN-01`, `RN-TRN-03`, `RN-TRN-04`

## 2. Descrição Funcional
> **COMO UM** Usuário habilitado (`STANDARD` ou `ADMIN`)  
> **EU QUERO** Registrar uma nova receita ou despesa preenchendo descrição, valor, data e categorias  
> **PARA QUE** Minha movimentação financeira seja contabilizada e passe a integrar meu balanço patrimonial.

## 3. Critérios de Aceitação
1. **Cenário 1: Cadastro bem-sucedido de uma despesa com subcategoria**
   - **Dado que** o usuário está na tela `/` e clica no botão `[data-testid="btn-new-transaction"]`,
   - **Quando** o modal de transação abre e o usuário preenche:
     - Descrição: "Compra no mercado" (`[data-testid="input-description"]`),
     - Valor: "250,50" (`[data-testid="input-amount"]`),
     - Data: "2026-10-09" (`[data-testid="input-date"]`),
     - Categoria: "Alimentação" (`[data-testid="select-category"]`),
     - Subcategoria: "Supermercado" (`[data-testid="select-subcategory"]`),
     - Tipo: Despesa selecionada (`[data-testid="radio-expense"]`),
   - **E** clica no botão de confirmação `[data-testid="submit-button"]`,
   - **Então** o sistema deve disparar `POST /api/transactions/` com payload `{ "description": "Compra no mercado", "amount": 250.5, "category": "Alimentação", "subcategory": "Supermercado", "date": "2026-10-09", "type": "EXPENSE" }`,
   - **E** a API deve responder com status HTTP `201 Created`,
   - **E** o modal deve fechar automaticamente,
   - **E** a nova transação deve aparecer no topo da tabela de transações,
   - **E** o card de despesas no resumo deve ser incrementado em R$ 250,50.

2. **Cenário 2: Mapeamento dinâmico de subcategorias ao trocar categoria**
   - **Dado que** o formulário de transação está aberto,
   - **Quando** o usuário seleciona a categoria "Moradia",
   - **Então** o select de subcategoria deve conter apenas as opções: "Aluguel", "Energia", "Água" e "Internet".
   - **Quando** o usuário altera a categoria para "Transporte",
   - **Então** a seleção anterior de subcategoria é resetada e o select passa a exibir: "Combustível", "Uber" e "Transporte Público".

3. **Cenário 3: Validação de campos obrigatórios**
   - **Dado que** o formulário de transação está aberto e campos obrigatórios estão vazios,
   - **Quando** o usuário clica em Confirmar,
   - **Então** o formulário HTML5 deve impedir a submissão e destacar os campos inválidos.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a página principal `/` autenticado como usuário `STANDARD`.
2. Clicar no botão com seletor `[data-testid="btn-new-transaction"]`.
3. Preencher o campo `[data-testid="input-description"]` com `"Assinatura de Streaming"`.
4. Digitar no campo `[data-testid="input-amount"]` o valor `"55,90"`.
5. Preencher a data `[data-testid="input-date"]` com a data corrente.
6. Selecionar no dropdown `[data-testid="select-category"]` a opção `"Lazer"`.
7. Selecionar no dropdown `[data-testid="select-subcategory"]` a opção `"Assinaturas"`.
8. Marcar o radio button `[data-testid="radio-expense"]`.
9. Clicar no botão `[data-testid="submit-button"]`.
10. Validar retorno HTTP `201 Created` da API REST.
11. Verificar se a descrição `"Assinatura de Streaming"` está presente na primeira linha da tabela.
