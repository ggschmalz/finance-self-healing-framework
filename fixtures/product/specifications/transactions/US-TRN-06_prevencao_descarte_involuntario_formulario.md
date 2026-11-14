# História de Uso: US-TRN-06 - Prevenção contra Descarte Involuntário de Formulário Sujo

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Baixa
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-09`

## 2. Descrição Funcional
> **COMO UM** Usuário preenchendo um lançamento financeiro  
> **EU QUERO** Ser advertido caso tente fechar a janela antes de salvar dados que foram digitados  
> **PARA QUE** Eu não perca acidentalmente as informações preenchidas por um clique involuntário fora do formulário.

## 3. Critérios de Aceitação
1. **Cenário 1: Advertência ao tentar fechar formulário com dados alterados**
   - **Dado que** o modal de transação foi aberto e o usuário digitou algum caractere na descrição ou valor (`isFormDirty === true`),
   - **Quando** ele clica no botão de fechar (`X`) ou fora da área do modal,
   - **Então** o formulário não deve ser fechado diretamente,
   - **E** o modal de confirmação `ConfirmModal` deve ser disparado com o título "Cancelar Lançamento?" e a mensagem "Você tem modificações não salvas no formulário. Deseja realmente descartar os dados?".

2. **Cenário 2: Confirmação do descarte de dados**
   - **Dado que** o modal de advertência de descarte está aberto,
   - **Quando** o usuário clica em "Sim, Descartar",
   - **Então** o formulário e o modal devem ser fechados e o estado de formulário sujo deve ser resetado.

3. **Cenário 3: Fechamento direto quando nenhum dado foi alterado**
   - **Dado que** o formulário foi aberto e nenhum campo foi alterado (`isFormDirty === false`),
   - **Quando** o usuário clica em fechar,
   - **Então** o modal deve fechar imediatamente sem disparar nenhum alerta.

## 4. Passos de Teste (Setup Inicial)
1. Abrir o modal de transação clicando em `[data-testid="btn-new-transaction"]`.
2. Digitar qualquer caractere no campo `[data-testid="input-description"]`.
3. Clicar no botão de fechar do modal.
4. Validar se o modal de confirmação é renderizado na tela.
5. Clicar em "Cancelar" no modal de confirmação e verificar se o formulário continua aberto com o texto digitado preservado.
6. Clicar novamente em fechar e, em seguida, clicar em "Sim, Descartar".
7. Confirmar fechamento completo do modal.
