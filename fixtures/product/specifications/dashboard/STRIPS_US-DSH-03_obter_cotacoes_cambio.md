# Formalização STRIPS: Obtenção de Cotações Cambiais Comerciais

*Este documento converte a História de Uso em um operador lógico compreensível pelo Planeador (Prolog).*

## 1. Identificação do Operador

* **Nome do Operador:** `obter_cotacoes_cambio(Usuario, Moeda1, Moeda2)`

* **História de Uso Referenciada:** US-DSH-03 (Monitoramento Cambial em Tempo Real com Fallback)

## 2. Estados Lógicos

### 2.1 Estado Inicial (Pré-condições)

Fatos que **precisam ser verdadeiros** no sistema (Base de Dados/Crenças) para que esta ação seja executável.

* `autenticado(Usuario)`

* `tela_ativa(Usuario, dashboard)`

### 2.2 Estado Final: Adições (Pós-condições)

Fatos que **passam a ser verdadeiros** (são adicionados ao estado do sistema) após a execução com sucesso.

* `cotacao_disponivel(Moeda1)`

* `cotacao_disponivel(Moeda2)`

### 2.3 Estado Final: Remoções (Pós-condições)

Fatos que **deixam de ser verdadeiros** (são removidos do estado do sistema) após a execução.

* `cotacao_pendente(Usuario)`

## Exemplo Prático em Sintaxe Prolog

*Representação final a ser ingerida pelo motor do Planeador.*

```prolog
operador(obter_cotacoes_cambio(Usuario, Moeda1, Moeda2),
    % Pre-condicoes
    [autenticado(Usuario), tela_ativa(Usuario, dashboard)],
    
    % Pos-condicoes (Adicoes)
    [cotacao_disponivel(Moeda1), cotacao_disponivel(Moeda2)],
    
    % Pos-condicoes (Remocoes)
    [cotacao_pendente(Usuario)]
).
```
