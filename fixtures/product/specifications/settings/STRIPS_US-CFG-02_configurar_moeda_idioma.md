# Formalização STRIPS: Configuração Regional de Moeda e Idioma

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma)`

* **História de Uso Referenciada:** US-CFG-02 (Configuração Regional de Moeda e Internacionalização)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `tela_ativa(Usuario, settings)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `moeda_padrao(Usuario, NovaMoeda)`

* `idioma_sistema(Usuario, NovoIdioma)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `moeda_anterior(Usuario)`

* `idioma_anterior(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma),
    % Pre-condicoes
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    
    % Pos-condicoes (Adicoes)
    [moeda_padrao(Usuario, NovaMoeda), idioma_sistema(Usuario, NovoIdioma)],
    
    % Pos-condicoes (Remocoes)
    [moeda_anterior(Usuario), idioma_anterior(Usuario)]
).
```
