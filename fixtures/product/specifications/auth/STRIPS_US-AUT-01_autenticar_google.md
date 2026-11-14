# Formalização STRIPS: Autenticação Federada Google OAuth2

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `autenticar_google(Email, Credencial)`

* **História de Uso Referenciada:** US-AUT-01 (Autenticação Federada via Google OAuth2)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `desconectado`

* `credencial_valida(Credencial)`

* `email_credencial(Credencial, Email)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `autenticado(Email)`

* `sessao_ativa(Email)`

* `token_acesso_valido(Email)`

* `usuario_registrado(Email)`

* `papel(Email, unassigned)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `desconectado`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(autenticar_google(Email, Credencial),
    % Pre-condicoes
    [desconectado, credencial_valida(Credencial), email_credencial(Credencial, Email)],
    
    % Pos-condicoes (Adicoes)
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email), usuario_registrado(Email), papel(Email, unassigned)],
    
    % Pos-condicoes (Remocoes)
    [desconectado]
).
```
