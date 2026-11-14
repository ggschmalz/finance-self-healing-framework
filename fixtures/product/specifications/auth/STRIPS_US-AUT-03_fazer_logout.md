# Formalização STRIPS: Encerramento de Sessão (Logout)

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `fazer_logout(Email)`

* **História de Uso Referenciada:** US-AUT-03 (Encerramento Seguro de Sessão - Logout)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Email)`

* `sessao_ativa(Email)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `desconectado`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `autenticado(Email)`

* `sessao_ativa(Email)`

* `token_acesso_valido(Email)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(fazer_logout(Email),
    % Pre-condicoes
    [autenticado(Email), sessao_ativa(Email)],
    
    % Pos-condicoes (Adicoes)
    [desconectado],
    
    % Pos-condicoes (Remocoes)
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email)]
).
```
