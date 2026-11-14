# Formalização STRIPS: Criação de Nova Fatura de Cartão

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planejador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento)`

* **História de Uso Referenciada:** US-CRD-01 (Criação de Nova Fatura de Cartão)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`

* `permissao_operacional(Usuario)`

* `dados_fatura_validos(Desc, Vencimento)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** após a execução com sucesso:

* `fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0)`

* `faturas_desatualizadas(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** após a execução:

*(Nenhum fato existente é removido no cadastro de nova fatura)*

## Exemplo Prático em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico:*

```prolog
operador(criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento),
    % Pre-condicoes
    [autenticado(Usuario), permissao_operacional(Usuario), dados_fatura_validos(Desc, Vencimento)],
    
    % Pos-condicoes (Adicoes)
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0), faturas_desatualizadas(Usuario)],
    
    % Pos-condicoes (Remocoes)
    []
).
```
