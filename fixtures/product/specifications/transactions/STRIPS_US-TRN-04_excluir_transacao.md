# Formalização STRIPS: Exclusão Definitiva de Transação

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `excluir_transacao(Usuario, Id)`

* **História de Uso Referenciada:** US-TRN-04 (Exclusão Definitiva de Transação)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `transacao_removida(Id, Usuario)`

* `resumo_desatualizado(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(excluir_transacao(Usuario, Id),
    % Pre-condicoes
    [autenticado(Usuario), transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)],
    
    % Pos-condicoes (Adicoes)
    [transacao_removida(Id, Usuario), resumo_desatualizado(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]
).
```
