# História de Uso: US-TRN-02 - Listagem Isolada e Resumo Contábil Reativo

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-02`, `RF-TRN-05`, `RN-TRN-01`, `RN-TRN-05`

## 2. Descrição Funcional
> **COMO UM** Usuário com lançamentos cadastrados  
> **EU QUERO** Visualizar a listagem de todas as minhas transações e os cartões de resumo contábil (Entradas, Saídas e Saldo Total)  
> **PARA QUE** Eu acompanhe a evolução do meu patrimônio e tenha visibilidade clara da minha saúde financeira.

## 3. Critérios de Aceitação
1. **Cenário 1: Isolamento estrito de dados entre usuários (Multi-tenancy)**
   - **Dado que** o Usuário A cadastrou uma transação com descrição "Salário A",
   - **E** o Usuário B cadastrou uma transação com descrição "Salário B",
   - **Quando** o Usuário A carrega a listagem em `/`,
   - **Então** ele deve visualizar somente "Salário A",
   - **E** nenhuma informação do Usuário B deve ser retornada pela API ou exibida na tela.

2. **Cenário 2: Cálculo determinístico dos cards de resumo contábil**
   - **Dado que** a listagem atual possui uma receita de R$ 5.000,00 e duas despesas de R$ 1.500,00 e R$ 500,00,
   - **Quando** o componente `Summary.tsx` processa a lista,
   - **Então** o elemento `[data-testid="summary-income"]` deve exibir `R$ 5.000,00`,
   - **E** o elemento `[data-testid="summary-expense"]` deve exibir `- R$ 2.000,00`,
   - **E** o elemento `[data-testid="summary-total"]` deve exibir `R$ 3.000,00`.

3. **Cenário 3: Destaque visual em caso de saldo negativo**
   - **Dado que** a soma das despesas excede a soma das receitas, resultando em saldo total negativo (ex.: -R$ 500,00),
   - **Então** o cartão de saldo total `[data-testid="card-total"]` deve assumir a cor de fundo vermelha (`bg-red-600`),
   - **E** o valor deve ser exibido com sinal negativo explícito.

## 4. Passos de Teste (Setup Inicial)
1. Criar via API ou interface 1 transação de receita (R$ 3.000,00) e 1 de despesa (R$ 1.000,00) para o usuário de teste.
2. Acessar a página `/`.
3. Validar se a requisição `GET /api/transactions/` retorna as 2 transações do usuário logado.
4. Ler o texto do elemento `[data-testid="summary-income"]` e validar que contém `"3.000,00"`.
5. Ler o texto do elemento `[data-testid="summary-expense"]` e validar que contém `"1.000,00"`.
6. Ler o texto do elemento `[data-testid="summary-total"]` e validar que contém `"2.000,00"`.
7. Verificar se o card de saldo total possui classe CSS correspondente a saldo positivo (`bg-brand-600`).
