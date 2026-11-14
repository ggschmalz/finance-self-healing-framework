# Formalização STRIPS: Alternância de Séries Visuais no Gráfico

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo)`

* **História de Uso Referenciada:** US-DSH-02 (Acompanhamento Gráfico de Evolução e Categorias)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `tela_ativa(Usuario, dashboard)`

* `modo_grafico(Usuario, ModoAnterior)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `modo_grafico(Usuario, NovoModo)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `modo_grafico(Usuario, ModoAnterior)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo),
    % Pre-condicoes
    [autenticado(Usuario), tela_ativa(Usuario, dashboard), modo_grafico(Usuario, ModoAnterior)],
    
    % Pos-condicoes (Adicoes)
    [modo_grafico(Usuario, NovoModo)],
    
    % Pos-condicoes (Remocoes)
    [modo_grafico(Usuario, ModoAnterior)]
).
```
