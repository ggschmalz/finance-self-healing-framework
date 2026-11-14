# História de Uso: US-CRD-04 - Exclusão Definitiva de Fatura de Cartão

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-04`, `RT-CRD-01`

## 2. Descrição Funcional
> **COMO UM** Usuário proprietário de uma fatura cadastrada por engano ou cancelada  
> **EU QUERO** Excluir definitivamente a fatura do sistema  
> **PARA QUE** Meus relatórios reflitam apenas compromissos válidos e a base seja mantida limpa.

## 3. Critérios de Aceitação
1. **Cenário 1: Exclusão com sucesso e resposta HTTP 204**
   - **Dado que** o usuário visualiza uma fatura na lista de faturas,
   - **Quando** ele aciona o fluxo de exclusão da fatura,
   - **Então** o sistema deve enviar `DELETE /api/credit-cards/invoices/<id>/`,
   - **E** a API deve responder com status HTTP `204 No Content`,
   - **E** o card da fatura deve ser removido instantaneamente da tela.

2. **Cenário 2: Exclusão em cascata das compras vinculadas (Cascade Delete)**
   - **Dado que** a fatura excluída continha 5 registros de compras associados (`CreditCardTransaction`),
   - **Quando** a exclusão da fatura é concluída com sucesso,
   - **Então** todas as 5 transações filhas devem ser automaticamente removidas da tabela de transações de cartão por integridade referencial (`on_delete=models.CASCADE`).

3. **Cenário 3: Bloqueio contra exclusão cruzada (Isolamento de Segurança)**
   - **Dado que** o Usuário A envia requisição `DELETE /api/credit-cards/invoices/<id>/` informando o ID de uma fatura criada pelo Usuário B,
   - **Então** a API deve responder com status HTTP `404 Not Found`,
   - **E** a fatura do Usuário B deve permanecer inalterada no banco.

## 4. Passos de Teste (Setup Inicial)
1. Criar uma fatura de teste via API ou interface e adicionar 1 item a ela.
2. Anotar o ID da fatura e o ID do item.
3. Disparar a requisição de remoção `DELETE /api/credit-cards/invoices/<id>/`.
4. Validar status de retorno HTTP `204 No Content`.
5. Tentar realizar `GET /api/credit-cards/invoices/<id>/` e validar retorno `404 Not Found`.
6. Tentar realizar `GET /api/credit-cards/transactions/<itemId>/` e validar retorno `404 Not Found`.
