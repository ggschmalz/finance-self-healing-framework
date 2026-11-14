# Formalização STRIPS: Alteração Administrativa de Papel de Usuário

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel)`

* **História de Uso Referenciada:** US-USR-02 (Gestão Administrativa de Contas e Papéis)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Admin)`

* `papel(Admin, admin)`

* `usuario_registrado(Alvo)`

* `papel(Alvo, PapelAntigo)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `papel(Alvo, NovoPapel)`

* `permissao_operacional(Alvo)`

* `tela_ativa(Alvo, transactions)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `papel(Alvo, PapelAntigo)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel),
    % Pre-condicoes
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAntigo)],
    
    % Pos-condicoes (Adicoes)
    [papel(Alvo, NovoPapel), permissao_operacional(Alvo), tela_ativa(Alvo, transactions)],
    
    % Pos-condicoes (Remocoes)
    [papel(Alvo, PapelAntigo)]
).
```
