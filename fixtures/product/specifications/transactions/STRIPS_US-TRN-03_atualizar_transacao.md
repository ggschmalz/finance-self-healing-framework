# Formalização STRIPS: Atualização de Lançamento Financeiro

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `atualizar_transacao(Usuario, Id, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)`

* **História de Uso Referenciada:** US-TRN-03 (Atualização de Lançamento Financeiro)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)`

* `dados_transacao_validos(NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `transacao(Id, Usuario, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)`

* `resumo_desatualizado(Usuario)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(atualizar_transacao(Usuario, Id, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData),
    % Pre-condicoes
    [autenticado(Usuario), transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga), dados_transacao_validos(NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)],
    
    % Pos-condicoes (Adicoes)
    [transacao(Id, Usuario, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData), resumo_desatualizado(Usuario)],
    
    % Pos-condicoes (Remocoes)
    [transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)]
).
```
