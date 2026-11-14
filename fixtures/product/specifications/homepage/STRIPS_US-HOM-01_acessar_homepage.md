# Formalização STRIPS: Acesso e Recepção na Homepage

*Este documento converte a História de Uso em um operador lógico formal compreensível pelo Planejador Simbólico (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `acessar_homepage(Usuario, Papel)`
* **História de Uso Referenciada:** US-HOM-01 (Recepção e Navegação Centralizada na Homepage)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`
* `permissao_operacional(Usuario)`
* `papel_usuario(Usuario, Papel)`
* `papel_valido_homepage(Papel)` *(onde Papel $\in$ [standard, admin])*

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso:

* `tela_ativa(Usuario, homepage)`
* `saudacao_exibida(Usuario)`
* `cards_funcionais_visiveis(Usuario, Papel)`
* `atalho_disponivel(Usuario, dashboard)`
* `atalho_disponivel(Usuario, transacoes)`
* `atalho_disponivel(Usuario, cartoes_credito)`
* `atalho_disponivel(Usuario, configuracoes)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução:

* `tela_ativa(Usuario, TelaAnterior)` *(onde TelaAnterior $\neq$ homepage)*

---

## 3. Representação em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico.*

```prolog
operador(acessar_homepage(Usuario, Papel),
    % Pre-condicoes
    [
        autenticado(Usuario),
        permissao_operacional(Usuario),
        papel_usuario(Usuario, Papel),
        member(Papel, [standard, admin])
    ],
    
    % Pos-condicoes (Adicoes)
    [
        tela_ativa(Usuario, homepage),
        saudacao_exibida(Usuario),
        cards_funcionais_visiveis(Usuario, Papel),
        atalho_disponivel(Usuario, dashboard),
        atalho_disponivel(Usuario, transacoes),
        atalho_disponivel(Usuario, cartoes_credito),
        atalho_disponivel(Usuario, configuracoes)
    ],
    
    % Pos-condicoes (Remocoes)
    [
        tela_ativa(Usuario, TelaAnterior)
    ]
).
```
