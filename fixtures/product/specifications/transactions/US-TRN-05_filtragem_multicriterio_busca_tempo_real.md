# História de Uso: US-TRN-05 - Filtragem Multicritério e Busca em Tempo Real

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-06`, `RF-TRN-07`

## 2. Descrição Funcional
> **COMO UM** Usuário gerenciando um grande volume de transações  
> **EU QUERO** Filtrar lançamentos por tipo, ano, categoria e buscar por palavras-chave em tempo real  
> **PARA QUE** Eu localize rapidamente transações específicas e analise recortes orçamentários delimitados.

## 3. Critérios de Aceitação
1. **Cenário 1: Busca textual dinâmica em tempo real**
   - **Dado que** a tabela exibe múltiplos lançamentos com diferentes descrições,
   - **Quando** o usuário digita "Farmácia" no campo `[data-testid="search-input"]`,
   - **Então** apenas as transações contendo o termo "Farmácia" (em descrição, categoria ou subcategoria) devem permanecer visíveis.

2. **Cenário 2: Aplicação combinada de filtros via modal**
   - **Dado que** o usuário abre o modal de filtros clicando em `[data-testid="btn-open-filters"]`,
   - **Quando** ele seleciona:
     - Tipo: "Saídas" (`[data-testid="filter-type"]`),
     - Categoria: "Alimentação" (`[data-testid="filter-category"]`),
     - Ano: "2026" (`[data-testid="filter-year"]`),
   - **E** clica em `[data-testid="btn-apply-filters"]`,
   - **Então** o modal fecha e a tabela passa a listar exclusivamente despesas de Alimentação ocorridas no ano de 2026,
   - **E** o botão de filtros passa a exibir um asterisco indicativo de filtros ativos (`Filtros *`).

3. **Cenário 3: Limpeza completa de filtros**
   - **Dado que** filtros personalizados estão ativos,
   - **Quando** o usuário abre o modal e clica em `[data-testid="btn-clear-filters"]`,
   - **Então** todos os seletores devem retornar para "Todos" (`ALL`) e a tabela deve restaurar a exibição completa das transações.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a tela `/` com dados variados na base.
2. Inserir o termo `"Aluguel"` no campo `[data-testid="search-input"]`.
3. Validar se todas as linhas renderizadas na tabela contêm o termo pesquisado.
4. Limpar o campo de busca.
5. Clicar no botão `[data-testid="btn-open-filters"]`.
6. No modal, selecionar `[data-testid="filter-type"]` com valor `"EXPENSE"`.
7. Clicar em `[data-testid="btn-apply-filters"]`.
8. Validar que nenhuma transação com valor verde/positivo (`INCOME`) está presente na listagem.
