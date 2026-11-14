# História de Uso: US-CRD-01 - Criação de Nova Fatura de Cartão

## 1. Metadados
- **Módulo:** Módulo 6 - Gestão de Cartões de Crédito e Faturas (CRD)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CRD-01`, `RN-CRD-01`, `RT-CRD-01`

## 2. Descrição Funcional
> **COMO UM** Usuário habilitado (`STANDARD` ou `ADMIN`)  
> **EU QUERO** Criar uma nova fatura de cartão de crédito especificando sua descrição e data de vencimento  
> **PARA QUE** Eu possa agrupar minhas despesas de cartão e controlar o pagamento no mês devido.

## 3. Critérios de Aceitação
1. **Cenário 1: Cadastro bem-sucedido de nova fatura de cartão**
   - **Dado que** o usuário está na tela `/credit-cards` e clica no botão com rótulo "Adicionar Fatura" (`[data-testid="btn-new-invoice"]`),
   - **Quando** o modal abre com o título "Nova Fatura de Cartão",
   - **E** o usuário preenche a descrição com "Fatura Setembro 2026",
   - **E** define a data de vencimento como "2026-10-10",
   - **E** clica no botão "Criar Fatura",
   - **Então** o sistema deve disparar `POST /api/credit-cards/invoices/` com payload:
     ```json
     {
       "description": "Fatura Setembro 2026",
       "due_date": "2026-10-10"
     }
     ```
   - **E** a API deve responder com status HTTP `201 Created` contendo `id`, `total_amount: 0.0`, `is_paid: false` e `transactions: []`,
   - **E** o modal deve fechar automaticamente,
   - **E** o novo card da fatura deve ser renderizado no topo da listagem com status "Pendente" e valor "R$ 0.00".

2. **Cenário 2: Validação de campos obrigatórios**
   - **Dado que** o modal de nova fatura está aberto,
   - **Quando** o usuário tenta submeter o formulário com o campo descrição vazio,
   - **Então** o formulário deve impedir o envio e solicitar o preenchimento dos campos obrigatórios.

3. **Cenário 3: Associação automática ao usuário autenticado (Multi-tenancy)**
   - **Dado que** a requisição `POST /api/credit-cards/invoices/` é enviada com token JWT válido,
   - **Então** o backend deve associar a fatura automaticamente a `request.user`, ignorando qualquer tentativa de injeção de ID de usuário externo.

## 4. Passos de Teste (Setup Inicial)
1. Autenticar no sistema com usuário habilitado (`STANDARD`).
2. Navegar para a página `/credit-cards`.
3. Clicar no botão com rótulo "Adicionar Fatura" (`[data-testid="btn-new-invoice"]`), que substituiu o rótulo legado "Nova Fatura".
4. No campo de descrição, digitar `"Fatura Setembro 2026"`.
5. No campo de data de vencimento, selecionar `"2026-10-10"`.
6. Clicar no botão `"Criar Fatura"`.
7. Validar resposta da API com status HTTP `201 Created`.
8. Validar que o card `"Fatura Setembro 2026"` está visível na tela exibindo vencimento `"10/10/2026"`, badge `"Pendente"` e valor `"R$ 0.00"`.

## 5. Histórico de Evolução de Requisitos (RFCs)
- **RFC-UI-CRD-01 (Padronização Visual de Ações):**
  - O botão de abertura do modal de cadastro de faturas teve sua label atualizada de `"Nova Fatura"` para `"Adicionar Fatura"` para alinhamento com a padronização do Design System do produto.
  - O atributo semântico `[data-testid="btn-new-invoice"]` foi mantido como contrato estável de acessibilidade e automação de testes.
