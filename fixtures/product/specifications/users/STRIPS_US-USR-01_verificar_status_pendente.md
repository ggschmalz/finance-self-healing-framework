# Formalização STRIPS: Bloqueio Preventivo de Usuário Pendente

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `verificar_status_pendente(Email)`

* **História de Uso Referenciada:** US-USR-01 (Bloqueio Preventivo e Notificação de Usuário Pendente)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Email)`

* `papel(Email, unassigned)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `tela_ativa(Email, waiting)`

* `acesso_bloqueado(Email)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `tela_ativa(Email, transactions)`

* `tela_ativa(Email, dashboard)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(verificar_status_pendente(Email),
    % Pre-condicoes
    [autenticado(Email), papel(Email, unassigned)],
    
    % Pos-condicoes (Adicoes)
    [tela_ativa(Email, waiting), acesso_bloqueado(Email)],
    
    % Pos-condicoes (Remocoes)
    [tela_ativa(Email, transactions), tela_ativa(Email, dashboard)]
).
```
