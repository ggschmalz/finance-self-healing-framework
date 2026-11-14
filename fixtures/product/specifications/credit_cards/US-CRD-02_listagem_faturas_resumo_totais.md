# História de Uso: US-CRD-02 - Listagem de Faturas com Resumo e Totais Acumulados

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-02`, `RN-CRD-01`, `RN-CRD-03`

## 2. Descrição Funcional
> **COMO UM** Usuário com faturas cadastradas  
> **EU QUERO** Visualizar a lista das minhas faturas com seus totais acumulados, datas de vencimento e status de pagamento  
> **PARA QUE** Eu tenha uma visão consolidada de todos os meus compromissos de cartão ordenados por vencimento.

## 3. Critérios de Aceitação
1. **Cenário 1: Ordenação cronológica decrescente por vencimento**
   - **Dado que** o usuário possui três faturas cadastradas:
     - Fatura A com vencimento em "2026-11-10",
     - Fatura B com vencimento em "2026-10-10",
     - Fatura C com vencimento em "2026-09-10",
   - **Quando** o usuário acessa a página `/credit-cards`,
   - **Então** as faturas devem ser renderizadas na ordem: Fatura A, seguida da Fatura B, seguida da Fatura C (`order_by('-due_date')`).

2. **Cenário 2: Exibição reativa e exata do valor acumulado da fatura**
   - **Dado que** uma fatura possui duas compras cadastradas nos valores de R$ 150,00 e R$ 85,50,
   - **Quando** o card da fatura é renderizado,
   - **Então** o elemento de total deve exibir o valor exato `R$ 235.50`.

3. **Cenário 3: Isolamento estrito de dados entre usuários (Multi-tenancy)**
   - **Dado que** o Usuário 1 possui a fatura "Fatura Pessoal - Usuário 1",
   - **E** o Usuário 2 possui a fatura "Fatura Corporativa - Usuário 2",
   - **Quando** o Usuário 1 acessa `/credit-cards`,
   - **Então** ele deve visualizar exclusivamente "Fatura Pessoal - Usuário 1",
   - **E** nenhuma informação do Usuário 2 deve ser exposta ou retornada pela requisição `GET /api/credit-cards/invoices/`.

4. **Cenário 4: Estado vazio (Empty state)**
   - **Dado que** o usuário ainda não cadastrou nenhuma fatura,
   - **Quando** ele acessa `/credit-cards`,
   - **Então** a tela deve exibir a interface sem erros de renderização, com a opção destacada para criar uma nova fatura.

## 4. Passos de Teste (Setup Inicial)
1. Autenticar como usuário `STANDARD`.
2. Garantir a existência de faturas na base para este usuário via seed ou API.
3. Navegar para a URL `/credit-cards`.
4. Verificar se a chamada `GET /api/credit-cards/invoices/` responde com status HTTP `200 OK`.
5. Localizar os elementos `[data-testid="invoice-card"]` (ou cards de fatura na listagem).
6. Verificar se o card superior possui a data de vencimento mais futura.
7. Verificar se o somatório exibido em cada card condiz com o campo `total_amount` da resposta da API.
