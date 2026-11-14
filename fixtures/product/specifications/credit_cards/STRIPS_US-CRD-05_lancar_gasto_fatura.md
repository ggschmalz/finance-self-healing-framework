# Formalização STRIPS: Lançamento de Gasto na Fatura

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data)`

* **História de Uso Referenciada:** US-CRD-05 (Lançamento de Gastos na Fatura)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)`

* `dados_gasto_validos(Desc, Valor, Cat, Data)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data)`

* `fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo)`

* `faturas_desatualizadas(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

* `fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)`

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), dados_gasto_validos(Desc, Valor, Cat, Data)],
    
    % Pos-condicoes (Adicoes)
    [gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]
).
```
