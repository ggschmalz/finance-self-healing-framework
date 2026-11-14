# Formalização STRIPS: Cancelamento de Edição em Formulário Sujo

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `cancelar_edicao_formulario(Usuario, Modal)`

* **História de Uso Referenciada:** US-TRN-06 (Prevenção contra Descarte Involuntário de Formulário)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `tela_ativa(Usuario, transactions)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `modal_fechado(Usuario, Modal)`

* `formulario_limpo(Usuario, Modal)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

*(Nenhum fato é removido)*

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(cancelar_edicao_formulario(Usuario, Modal),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, transactions)],
    
    % Pos-condicoes (Adicoes)
    [modal_fechado(Usuario, Modal), formulario_limpo(Usuario, Modal)],
    
    % Pos-condicoes (Remocoes)
    []
).
```
