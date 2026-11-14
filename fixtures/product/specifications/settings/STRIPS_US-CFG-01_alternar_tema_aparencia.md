# Formalização STRIPS: Customização de Tema e Paleta de Cores

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores)`

* **História de Uso Referenciada:** US-CFG-01 (Customização de Aparência - Modo Escuro e Paletas)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `tela_ativa(Usuario, settings)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `tema_ativo(Usuario, ModoEscuro)`

* `paleta_ativa(Usuario, PaletaCores)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `tema_anterior(Usuario)`

* `paleta_anterior(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores),
    % Pre-condicoes
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    
    % Pos-condicoes (Adicoes)
    [tema_ativo(Usuario, ModoEscuro), paleta_ativa(Usuario, PaletaCores)],
    
    % Pos-condicoes (Remocoes)
    [tema_anterior(Usuario), paleta_anterior(Usuario)]
).
```
