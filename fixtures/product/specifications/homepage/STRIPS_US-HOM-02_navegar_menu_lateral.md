# Formalização STRIPS: Navegação e Ordenação do Menu Lateral

*Este documento converte a História de Uso em um operador lógico formal compreensível pelo Planejador Simbólico (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `navegar_menu_lateral(Usuario, Origem, Destino)`
* **História de Uso Referenciada:** US-HOM-02 (Padronização e Reordenação Estrita do Menu Lateral)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema para que esta ação seja executável:

* `autenticado(Usuario)`
* `permissao_operacional(Usuario)`
* `tela_ativa(Usuario, Origem)`
* `item_menu_autorizado(Usuario, Destino)`
* `ordem_menu_estrita(Destino)` *(respeitando a hierarquia: homepage -> dashboard -> transacoes -> cartoes_credito -> usuarios -> configuracoes)*

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso:

* `tela_ativa(Usuario, Destino)`
* `item_menu_ativo(Destino)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução:

* `tela_ativa(Usuario, Origem)`
* `item_menu_ativo(Origem)`

---

## 3. Representação em Sintaxe Prolog

*Representação formal para o motor do Planejador Simbólico.*

```prolog
operador(navegar_menu_lateral(Usuario, Origem, Destino),
    % Pre-condicoes
    [
        autenticado(Usuario),
        permissao_operacional(Usuario),
        tela_ativa(Usuario, Origem),
        item_menu_autorizado(Usuario, Destino)
    ],
    
    % Pos-condicoes (Adicoes)
    [
        tela_ativa(Usuario, Destino),
        item_menu_ativo(Destino)
    ],
    
    % Pos-condicoes (Remocoes)
    [
        tela_ativa(Usuario, Origem),
        item_menu_ativo(Origem)
    ]
).
```
