# História de Uso: US-DSH-02 - Acompanhamento Gráfico de Evolução e Categorias

## 1. Metadados
- **Módulo:** Módulo 4 - Análise Consolidada e Inteligência Financeira - Dashboard (DSH)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-DSH-03`, `RF-DSH-04`, `RF-DSH-05`

## 2. Descrição Funcional
> **COMO UM** Usuário analisando tendências financeiras  
> **EU QUERO** Interagir com gráficos de evolução mensal e de gastos por categoria  
> **PARA QUE** Eu identifique períodos de maior consumo e compreenda onde concentro a maior parte dos meus gastos.

## 3. Critérios de Aceitação
1. **Cenário 1: Renderização do gráfico de evolução temporal (12 Meses)**
   - **Dado que** o dashboard está carregado,
   - **Então** um gráfico de área ApexCharts deve ser renderizado com 12 pontos no eixo X (Janeiro a Dezembro),
   - **E** exibir a curva de receitas em verde e a curva de despesas em vermelho.

2. **Cenário 2: Alternância de séries visuais no gráfico**
   - **Dado que** o gráfico exibe ambas as séries ("AMBOS"),
   - **Quando** o usuário clica no botão "ENTRADAS",
   - **Então** a curva de despesas deve ser ocultada, mantendo apenas a de receitas.
   - **Quando** o usuário clica no botão "SAÍDAS",
   - **Então** a curva de receitas deve ser ocultada, mantendo apenas a de despesas.

3. **Cenário 3: Distribuição de despesas por categoria**
   - **Dado que** existem despesas categorizadas no ano,
   - **Então** o payload da API deve ordenar as categorias de despesa em ordem decrescente de valor no array `category_distribution`.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a rota `/dashboard`.
2. Verificar a presença do componente gráfico de evolução mensal.
3. Clicar no botão seletor de série `"ENTRADAS"`.
4. Verificar se a legenda e as séries ativas no ApexCharts refletem apenas a série verde de receitas.
5. Clicar no botão `"SAÍDAS"` e verificar exibição exclusiva das despesas.
6. Retornar para `"AMBOS"` e certificar que as duas curvas voltam a ser desenhadas simultaneamente.
