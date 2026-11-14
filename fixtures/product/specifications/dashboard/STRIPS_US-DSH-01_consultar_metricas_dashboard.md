# Formalização STRIPS: Consulta de Métricas Agregadas do Dashboard

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `consultar_metricas_dashboard(Usuario, Ano)`

* **História de Uso Referenciada:** US-DSH-01 (Consolidação Anual de Indicadores Orçamentários)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `tela_ativa(Usuario, dashboard)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `dashboard_carregado(Usuario, Ano)`

* `resumo_anual(Usuario, Ano)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `dashboard_desatualizado(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(consultar_metricas_dashboard(Usuario, Ano),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard)],
    
    % Pos-condicoes (Adicoes)
    [dashboard_carregado(Usuario, Ano), resumo_anual(Usuario, Ano)],
    
    % Pos-condicoes (Remocoes)
    [dashboard_desatualizado(Usuario)]
).
```
