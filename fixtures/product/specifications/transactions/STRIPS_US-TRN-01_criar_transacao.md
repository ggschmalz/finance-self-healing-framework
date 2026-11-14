# Formalização STRIPS: Cadastro de Nova Transação Financeira

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data)`

* **História de Uso Referenciada:** US-TRN-01 (Cadastro de Nova Transação Financeira)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)`

* `resumo_desatualizado(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

*(Nenhum fato é removido na criação de um novo registro)*

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)],
    
    % Pos-condicoes (Adicoes)
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data), resumo_desatualizado(Usuario)],
    
    % Pos-condicoes (Remocoes)
    []
).
```
