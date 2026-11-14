# Formalização STRIPS: Consulta e Atualização do Resumo Contábil

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `consultar_resumo_transacoes(Usuario)`

* **História de Uso Referenciada:** US-TRN-02 (Listagem Isolada e Resumo Contábil Reativo)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `resumo_desatualizado(Usuario)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `resumo_atualizado(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `resumo_desatualizado(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(consultar_resumo_transacoes(Usuario),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), resumo_desatualizado(Usuario)],
    
    % Pos-condicoes (Adicoes)
    [resumo_atualizado(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [resumo_desatualizado(Usuario)]
).
```
