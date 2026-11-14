# Formalização STRIPS: Alternância de Status de Liquidação da Fatura

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus)`

* **História de Uso Referenciada:** US-CRD-03 (Alternância de Status de Liquidação da Fatura)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)`

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)],
    
    % Pos-condicoes (Adicoes)
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)],
    
    % Pos-condicoes (Remocoes)
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]
).
```
