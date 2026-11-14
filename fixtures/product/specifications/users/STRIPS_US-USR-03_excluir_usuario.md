# Formalização STRIPS: Exclusão Administrativa de Conta de Usuário

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `excluir_usuario(Admin, Alvo, PapelAlvo)`

* **História de Uso Referenciada:** US-USR-03 (Exclusão Administrativa de Contas de Usuários)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Admin)`

* `papel(Admin, admin)`

* `usuario_registrado(Alvo)`

* `papel(Alvo, PapelAlvo)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `usuario_excluido(Alvo)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `usuario_registrado(Alvo)`

* `papel(Alvo, PapelAlvo)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(excluir_usuario(Admin, Alvo, PapelAlvo),
    % Pre-condicoes
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAlvo)],
    
    % Pos-condicoes (Adicoes)
    [usuario_excluido(Alvo)],
    
    % Pos-condicoes (Remocoes)
    [usuario_registrado(Alvo), papel(Alvo, PapelAlvo)]
).
```
