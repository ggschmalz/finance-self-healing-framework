# História de Uso: US-CRD-03 - Alternância de Status de Liquidação da Fatura

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-03`, `RN-CRD-04`

## 2. Descrição Funcional
> **COMO UM** Usuário gerenciando seus pagamentos  
> **EU QUERO** Alternar facilmente o status de uma fatura entre Pendente e Pago com um único clique  
> **PARA QUE** Eu mantenha o controle visual sobre quais faturas já foram liquidadas e quais ainda exigem desembolso.

## 3. Critérios de Aceitação
1. **Cenário 1: Marcar fatura pendente como Paga**
   - **Dado que** uma fatura está com status "Pendente" (`is_paid: false`),
   - **Quando** o usuário clica no botão "Marcar como Pago" (`[data-testid="btn-toggle-payment"]`),
   - **Então** o sistema deve disparar `PATCH /api/credit-cards/invoices/<id>/` com payload `{"is_paid": true}`,
   - **E** a API deve responder com status HTTP `200 OK`,
   - **E** o badge da fatura deve mudar para a cor verde com texto "Pago",
   - **E** o texto do botão de ação deve mudar para "Marcar como Pendente".

2. **Cenário 2: Reverter fatura paga para Pendente**
   - **Dado que** uma fatura está com status "Pago" (`is_paid: true`),
   - **Quando** o usuário clica no botão "Marcar como Pendente",
   - **Então** o sistema deve disparar `PATCH /api/credit-cards/invoices/<id>/` com payload `{"is_paid": false}`,
   - **E** a API deve responder com status HTTP `200 OK`,
   - **E** o badge da fatura deve assumir a cor âmbar com texto "Pendente",
   - **E** o botão de ação deve voltar a exibir "Marcar como Pago".

3. **Cenário 3: Não bloqueio de lançamentos após liquidação**
   - **Dado que** a fatura foi marcada como "Paga",
   - **Quando** o usuário navega para os detalhes dessa fatura,
   - **Então** o sistema ainda deve permitir a adição ou edição de compras caso o usuário precise registrar despesas retroativas.

## 4. Passos de Teste (Setup Inicial)
1. Acessar `/credit-cards` autenticado.
2. Identificar um card de fatura que esteja com o badge `"Pendente"`.
3. Clicar no botão `"Marcar como Pago"` pertencente ao card.
4. Validar requisição `PATCH /api/credit-cards/invoices/<id>/` com status `200 OK`.
5. Verificar se o badge do card atualiza imediatamente para `"Pago"` (fundo verde).
6. Clicar novamente no mesmo botão, agora exibindo `"Marcar como Pendente"`.
7. Verificar se o badge retorna para `"Pendente"` (fundo âmbar).
