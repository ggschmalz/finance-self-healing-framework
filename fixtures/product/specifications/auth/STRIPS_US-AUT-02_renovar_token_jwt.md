# Formalização STRIPS: Renovação Transparente de Token JWT

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `renovar_token_jwt(Email, RefreshToken)`

* **História de Uso Referenciada:** US-AUT-02 (Renovação Transparente de Sessão JWT)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Email)`

* `token_expirado(Email)`

* `refresh_token_valido(Email, RefreshToken)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `token_acesso_valido(Email)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `token_expirado(Email)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(renovar_token_jwt(Email, RefreshToken),
    % Pre-condicoes
    [autenticado(Email), token_expirado(Email), refresh_token_valido(Email, RefreshToken)],
    
    % Pos-condicoes (Adicoes)
    [token_acesso_valido(Email)],
    
    % Pos-condicoes (Remocoes)
    [token_expirado(Email)]
).
```
