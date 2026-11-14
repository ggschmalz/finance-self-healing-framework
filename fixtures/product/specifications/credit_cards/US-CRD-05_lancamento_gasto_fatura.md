# História de Uso: US-CRD-05 - Lançamento de Gastos na Fatura

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-05`, `RN-CRD-03`, `RT-CRD-02`

## 2. Descrição Funcional
> **COMO UM** Usuário gerenciando os gastos de uma fatura  
> **EU QUERO** Lançar compras individuais dentro de uma fatura informando descrição, valor com máscara monetária, categoria e data da compra  
> **PARA QUE** Eu tenha o detalhamento minucioso de onde gastei no cartão e o valor total da fatura seja recalculado.

## 3. Critérios de Aceitação
1. **Cenário 1: Cadastro bem-sucedido de compra na fatura**
   - **Dado que** o usuário está na tela de detalhes da fatura `/credit-cards/invoice/:id`,
   - **Quando** ele clica no botão "Novo Gasto" (`[data-testid="btn-new-card-expense"]`),
   - **E** o modal abre com o título "Lançar Gasto no Cartão",
   - **E** o usuário preenche:
     - Descrição: "Restaurante Italiano",
     - Valor monetário: "180,00" (formatado com máscara monetária),
     - Categoria: "Alimentação",
     - Data: "2026-09-15",
   - **E** clica no botão "Salvar Gasto",
   - **Então** o sistema deve disparar `POST /api/credit-cards/transactions/` com payload:
     ```json
     {
       "invoice": "<id_da_fatura>",
       "description": "Restaurante Italiano",
       "amount": 180.0,
       "category": "Alimentação",
       "date": "2026-09-15"
     }
     ```
   - **E** a API deve responder com status HTTP `201 Created`,
   - **E** o modal deve fechar,
   - **E** o novo item deve constar na tabela de gastos da fatura,
   - **E** o cabeçalho "Valor Total da Fatura" deve ser incrementado determinística e reativamente em R$ 180,00.

2. **Cenário 2: Formatação por máscara de entrada monetária**
   - **Dado que** o usuário está digitando no campo de valor,
   - **Quando** o usuário digita os dígitos `1`, `8`, `0`, `0`, `0`,
   - **Então** o campo de input com máscara deve exibir o texto formatado `180,00`.

3. **Cenário 3: Validação de campo descrição e valor**
   - **Dado que** o formulário de novo gasto está aberto com descrição ou valor nulos,
   - **Quando** o usuário tenta submeter o formulário,
   - **Então** a submissão deve ser barrada até que todos os campos obrigatórios sejam providos.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a rota `/credit-cards`.
2. Clicar em "Ver Detalhes" de uma fatura existente.
3. Verificar o valor exibido no cabeçalho `"Valor Total da Fatura"` (ex.: R$ 0.00).
4. Clicar no botão `[data-testid="btn-new-card-expense"]` ("Novo Gasto").
5. Digitar no campo de descrição: `"Farmácia"`.
6. Digitar no campo de valor monetário: `"75,40"`.
7. Digitar ou selecionar a categoria: `"Saúde"`.
8. Preencher a data: `"2026-09-18"`.
9. Clicar em `"Salvar Gasto"`.
10. Validar status HTTP `201 Created`.
11. Validar que o cabeçalho de total da fatura agora exibe o valor `"R$ 75.40"`.
12. Validar que uma nova linha com `"Farmácia"` e `"R$ 75.40"` está presente na tabela de gastos.
