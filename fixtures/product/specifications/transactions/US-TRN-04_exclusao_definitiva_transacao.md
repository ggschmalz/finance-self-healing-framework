# História de Uso: US-TRN-04 - Exclusão Definitiva de Transação

## 1. Metadados
- **Módulo:** Módulo 3 - Gestão de Lançamentos Financeiros e Transações (TRN)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-TRN-04`, `RN-TRN-02`

## 2. Descrição Funcional
> **COMO UM** Usuário proprietário de uma transação  
> **EU QUERO** Excluir uma transação financeira mediante confirmação prévia  
> **PARA QUE** Registros incorretos ou duplicados sejam removidos permanentemente da minha contabilidade.

## 3. Critérios de Aceitação
1. **Cenário 1: Exclusão confirmada de registro**
   - **Dado que** o usuário clica no botão "Excluir" em uma linha de transação na tabela,
   - **Quando** o modal de confirmação `ConfirmModal` é exibido com o título "Excluir Definitivamente?",
   - **E** o usuário clica no botão "Sim, Excluir" (`[data-testid="btn-accept-confirm"]`),
   - **Então** o sistema deve enviar `DELETE /api/transactions/<id>/`,
   - **E** a API deve retornar status HTTP `204 No Content`,
   - **E** a transação deve ser excluída da base de dados e removida da tabela,
   - **E** os valores do resumo contábil devem ser recalculados imediatamente.

2. **Cenário 2: Desistência da exclusão**
   - **Dado que** o modal de confirmação de exclusão está visível,
   - **Quando** o usuário clica em "Cancelar" (`[data-testid="btn-cancel-confirm"]`),
   - **Então** o modal deve fechar sem emitir nenhuma requisição de rede e a transação deve permanecer na tabela.

## 4. Passos de Teste (Setup Inicial)
1. Selecionar uma transação de teste visível na tabela.
2. Clicar no botão `Excluir` da respectiva linha.
3. Verificar a abertura do `ConfirmModal` com a pergunta de confirmação.
4. Clicar no botão `[data-testid="btn-accept-confirm"]`.
5. Validar a chamada de rede `DELETE /api/transactions/<id>/` com resposta HTTP `204 No Content`.
6. Confirmar que a linha correspondente desapareceu da listagem da interface.
