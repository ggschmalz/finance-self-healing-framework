# História de Uso: US-CRD-07 - Apropriação Contábil no Dashboard por Regime de Vencimento

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-07`, `RN-CRD-02`

## 2. Descrição Funcional
> **COMO UM** Usuário analisando meu orçamento no Dashboard  
> **EU QUERO** Que os gastos do meu cartão de crédito afetem meu fluxo de despesas no mês do vencimento da fatura e constem agrupados na categoria "Cartão de Crédito"  
> **PARA QUE** Minha análise de liquidez reflita o momento real do desembolso de caixa (Regra $M+1$) e meus gráficos sejam precisos.

## 3. Critérios de Aceitação
1. **Cenário 1: Diferimento contábil da despesa para o mês de vencimento ($M+1$)**
   - **Dado que** o usuário realizou compras com cartão no mês de Janeiro (ex.: 15/01/2026) totalizando R$ 800,00,
   - **E** essas compras estão vinculadas a uma fatura com data de vencimento em Fevereiro (ex.: 10/02/2026),
   - **Quando** o usuário consulta o Dashboard do ano de 2026 (`GET /api/dashboard/?year=2026`),
   - **Então** o mês de Janeiro (`month = 1`) no array `monthly_evolution` não deve computar os R$ 800,00 do cartão,
   - **E** o mês de Fevereiro (`month = 2`) no array `monthly_evolution` deve incorporar os R$ 800,00 no campo `expense`.

2. **Cenário 2: Consolidação da categoria dinâmica "Cartão de Crédito"**
   - **Dado que** o total de compras em faturas com vencimento no ano de 2026 totaliza R$ 1.500,00,
   - **Quando** o usuário acessa o Dashboard com o ano de 2026 selecionado,
   - **Então** a lista `category_distribution` deve conter um item com `category: "Cartão de Crédito"` e `amount: 1500.0`,
   - **E** o gráfico Donut/Pizza de categorias deve renderizar a fatia correspondente a "Cartão de Crédito".

3. **Cenário 3: Impacto consolidado nas métricas anuais (Total Expense e Balance)**
   - **Dado que** o usuário possui receitas de R$ 10.000,00 e despesas convencionais de R$ 4.000,00 no ano,
   - **E** possui faturas de cartão com vencimento no mesmo ano totalizando R$ 2.000,00,
   - **Quando** o Dashboard processa o resumo anual (`summary`),
   - **Então** `total_income` deve ser `10000.0`,
   - **E** `total_expense` deve ser `6000.0` (4.000 convencionais + 2.000 de cartão),
   - **E** `balance` deve ser `4000.0` (10.000 - 6.000).

## 4. Passos de Teste (Setup Inicial)
1. Cadastrar uma fatura com vencimento para `"2026-03-10"`.
2. Adicionar uma despesa de cartão de `"R$ 500,00"` nessa fatura, com data de compra `"2026-02-15"`.
3. Navegar para o `/dashboard`.
4. Garantir que o ano selecionado no dropdown seja `2026`.
5. Interceptar a resposta de `GET /api/dashboard/?year=2026`.
6. Validar que no mês 2 (Fevereiro) o montante de R$ 500 não é somado.
7. Validar que no mês 3 (Março) o valor de `expense` inclui os R$ 500 da fatura.
8. Validar no array `category_distribution` a existência de `{"category": "Cartão de Crédito", "amount": 500.0}`.
9. Validar que o `total_expense` anual reflete a soma da fatura.
