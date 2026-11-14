# Formalização STRIPS: Filtragem Multicritério e Busca de Transações

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca)`

* **História de Uso Referenciada:** US-TRN-05 (Filtragem Multicritério e Busca em Tempo Real)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `tela_ativa(Usuario, transactions)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `filtro_ativo(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca)`

* `lista_filtrada(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `filtro_anterior(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca),
    % Pre-condicoes
    [autenticado(Usuario), tela_ativa(Usuario, transactions)],
    
    % Pos-condicoes (Adicoes)
    [filtro_ativo(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca), lista_filtrada(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [filtro_anterior(Usuario)]
).
```
