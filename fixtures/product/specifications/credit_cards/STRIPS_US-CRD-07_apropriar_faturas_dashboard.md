# Formalização STRIPS: Apropriação de Faturas no Dashboard

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `apropriar_faturas_dashboard(Usuario, Ano)`

* **História de Uso Referenciada:** US-CRD-07 (Apropriação Contábil no Dashboard por Regime de Vencimento)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `tela_ativa(Usuario, dashboard)`

* `faturas_atualizadas(Usuario)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `dashboard_com_cartao_consolidado(Usuario, Ano)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

* `dashboard_desatualizado(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(apropriar_faturas_dashboard(Usuario, Ano),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard), faturas_atualizadas(Usuario)],
    
    % Pos-condicoes (Adicoes)
    [dashboard_com_cartao_consolidado(Usuario, Ano)],
    
    % Pos-condicoes (Remocoes)
    [dashboard_desatualizado(Usuario)]
).
```
