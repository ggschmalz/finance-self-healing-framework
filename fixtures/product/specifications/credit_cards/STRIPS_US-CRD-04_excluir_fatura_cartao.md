# Formalização STRIPS: Exclusão de Fatura de Cartão

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `excluir_fatura_cartao(Usuario, FaturaId)`

* **História de Uso Referenciada:** US-CRD-04 (Exclusão Definitiva de Fatura de Cartão)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `fatura_removida(FaturaId, Usuario)`

* `faturas_desatualizadas(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)`

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(excluir_fatura_cartao(Usuario, FaturaId),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)],
    
    % Pos-condicoes (Adicoes)
    [fatura_removida(FaturaId, Usuario), faturas_desatualizadas(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]
).
```
