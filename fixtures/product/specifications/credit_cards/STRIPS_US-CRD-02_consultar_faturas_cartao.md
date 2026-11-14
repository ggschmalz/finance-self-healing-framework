# Formalização STRIPS: Consulta e Resumo de Faturas de Cartão

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `consultar_faturas_cartao(Usuario)`

* **História de Uso Referenciada:** US-CRD-02 (Listagem de Faturas com Resumo e Totais Acumulados)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `tela_ativa(Usuario, credit_cards)`

* `faturas_desatualizadas(Usuario)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `faturas_atualizadas(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

* `faturas_desatualizadas(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(consultar_faturas_cartao(Usuario),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, credit_cards), faturas_desatualizadas(Usuario)],
    
    % Pos-condicoes (Adicoes)
    [faturas_atualizadas(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [faturas_desatualizadas(Usuario)]
).
```
