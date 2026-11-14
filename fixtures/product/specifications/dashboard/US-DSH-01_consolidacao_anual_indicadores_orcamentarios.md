# História de Uso: US-DSH-01 - Consolidação Anual de Indicadores Orçamentários

## 1. Metadados
- **Módulo:** Módulo 4 - Análise Consolidada e Inteligência Financeira - Dashboard (DSH)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-DSH-01`, `RF-DSH-02`, `RN-DSH-01`, `RN-DSH-02`

## 2. Descrição Funcional
> **COMO UM** Usuário gerenciando seu orçamento  
> **EU QUERO** Visualizar o balanço consolidado de receitas, despesas e saldo líquido por ano  
> **PARA QUE** Eu avalie o resultado financeiro anual consolidado e compare o desempenho entre anos fiscais.

## 3. Critérios de Aceitação
1. **Cenário 1: Consulta de métricas anuais agregadas via API**
   - **Dado que** o usuário acessa a rota `/dashboard`,
   - **Quando** a página carrega,
   - **Então** o sistema deve disparar `GET /api/dashboard/?year=<ANO_ATUAL>`,
   - **E** receber o payload com `summary` contendo `total_income`, `total_expense` e `balance`,
   - **E** renderizar os 3 cartões de indicadores anuais com os valores monetários exatos.

2. **Cenário 2: Integridade contábil do balanço anual**
   - **Dado que** o backend calcula o balanço anual,
   - **Então** o valor de `balance` retornado deve ser matematicamente igual a `total_income - total_expense`,
   - **E** a soma das receitas mensais dos 12 meses deve coincidir com `total_income`.

3. **Cenário 3: Alternância de ano de análise**
   - **Dado que** o usuário seleciona um ano diferente no dropdown de anos (ex.: "2025"),
   - **Quando** a seleção é confirmada,
   - **Então** o dashboard deve recomputar e atualizar todos os valores exibidos para corresponderem às transações do ano selecionado.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a página `/dashboard`.
2. Validar chamada `GET /api/dashboard/` e retorno com status HTTP `200 OK`.
3. Localizar os 3 cards de totais: Receitas, Despesas e Total Líquido.
4. Capturar os valores numéricos exibidos nos cards.
5. Validar a equação: `Total Líquido == Receitas - Despesas`.
6. Selecionar outro ano no dropdown de anos e validar a atualização dinâmica dos cartões.
