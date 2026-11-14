# Catálogo de Formalização STRIPS (Operadores do Planeador) - MonetizAI

Este documento consolida os **17 Operadores Lógicos STRIPS** derivados das Histórias de Uso da aplicação **MonetizAI (Finance App)**, acrescidos do operador auxiliar de navegação entre telas. A estrutura converte cada capacidade do sistema em um operador formal composto por pré-condições, adições e remoções de estado, perfeitamente compatível com o motor do **Planeador Simbólico em Prolog** e os agentes de automação autônoma.

---

## Índice dos Operadores STRIPS

| ID História | Nome do Operador em Prolog | Propósito Funcional |
| :--- | :--- | :--- |
| **US-AUT-01** | `autenticar_google(Email, Credencial)` | Autenticação social e criação de sessão JWT com papel inicial unassigned |
| **US-AUT-02** | `renovar_token_jwt(Email, RefreshToken)` | Renovação de token de acesso expirado |
| **US-AUT-03** | `fazer_logout(Email)` | Encerramento de sessão ativa e expurgo de credenciais |
| **US-USR-01** | `verificar_status_pendente(Email)` | Bloqueio de rota e exibição de tela de espera |
| **US-USR-02** | `alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel)` | Gestão RBAC de permissões de usuário e liberação operacional |
| **US-USR-03** | `excluir_usuario(Admin, Alvo, PapelAlvo)` | Exclusão administrativa de conta de usuário |
| **US-TRN-01** | `criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data)` | Inserção de novo lançamento contábil |
| **US-TRN-02** | `consultar_resumo_transacoes(Usuario)` | Cálculo reativo e exibição dos cards de resumo contábil |
| **US-TRN-03** | `atualizar_transacao(Usuario, Id, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)` | Modificação de dados de uma transação existente |
| **US-TRN-04** | `excluir_transacao(Usuario, Id)` | Remoção definitiva de transação no banco de dados |
| **US-TRN-05** | `filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca)` | Aplicação combinada de filtros e busca em tempo real |
| **US-TRN-06** | `cancelar_edicao_formulario(Usuario, Modal)` | Fechamento seguro de formulário com alterações pendentes |
| **US-DSH-01** | `consultar_metricas_dashboard(Usuario, Ano)` | Agregação anual de indicadores financeiros |
| **US-DSH-02** | `alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo)` | Alternância de séries temporais de receitas/despesas |
| **US-DSH-03** | `obter_cotacoes_cambio(Usuario, Moeda1, Moeda2)` | Obtenção de cotações comerciais USD/EUR com fallback |
| **US-CFG-01** | `alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores)` | Seleção de Dark Mode e paleta de cores |
| **US-CFG-02** | `configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma)` | Parametrização regional de moeda e idioma |
| **US-CRD-01** | `criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento)` | Cadastro de nova fatura de cartão com data de vencimento |
| **US-CRD-02** | `consultar_faturas_cartao(Usuario)` | Listagem de faturas e visualização de totais acumulados |
| **US-CRD-03** | `alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus)` | Transição de status da fatura entre Pendente e Pago |
| **US-CRD-04** | `excluir_fatura_cartao(Usuario, FaturaId)` | Exclusão definitiva de fatura e remoção em cascata dos gastos |
| **US-CRD-05** | `lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data)` | Inclusão de compra na fatura e recálculo reativo do total |
| **US-CRD-06** | `excluir_gasto_fatura(Usuario, FaturaId, GastoId, Valor)` | Remoção individual de item da fatura com abatimento do valor |
| **US-CRD-07** | `apropriar_faturas_dashboard(Usuario, Ano)` | Consolidação contábil no Dashboard por regime de vencimento (M+1) |
| **US-HOM-01** | `acessar_homepage(Usuario, Papel)` | Acesso e recepção na Homepage com catálogo de cards customizado por perfil |
| **US-HOM-02** | `navegar_menu_lateral(Usuario, Origem, Destino)` | Navegação estruturada e ordenação estrita do menu lateral |
| **AUX-NAV-01** | `navegar_para_tela(Usuario, TelaOrigem, TelaDestino)` | Navegação entre telas do sistema (transactions, dashboard, settings, credit_cards) |

---

## 1. Operadores do Módulo de Autenticação (AUT)

### 1.1. Operador: `autenticar_google(Email, Credencial)`
* **História de Uso Referenciada:** US-AUT-01
* **Pré-condições:** `[desconectado, credencial_valida(Credencial), email_credencial(Credencial, Email)]`
* **Pós-condições (Adições):** `[autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email), usuario_registrado(Email), papel(Email, unassigned)]`
* **Pós-condições (Remoções):** `[desconectado]`

```prolog
operador(autenticar_google(Email, Credencial),
    [desconectado, credencial_valida(Credencial), email_credencial(Credencial, Email)],
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email), usuario_registrado(Email), papel(Email, unassigned)],
    [desconectado]
).
```

### 1.2. Operador: `renovar_token_jwt(Email, RefreshToken)`
* **História de Uso Referenciada:** US-AUT-02
* **Pré-condições:** `[autenticado(Email), token_expirado(Email), refresh_token_valido(Email, RefreshToken)]`
* **Pós-condições (Adições):** `[token_acesso_valido(Email)]`
* **Pós-condições (Remoções):** `[token_expirado(Email)]`

```prolog
operador(renovar_token_jwt(Email, RefreshToken),
    [autenticado(Email), token_expirado(Email), refresh_token_valido(Email, RefreshToken)],
    [token_acesso_valido(Email)],
    [token_expirado(Email)]
).
```

### 1.3. Operador: `fazer_logout(Email)`
* **História de Uso Referenciada:** US-AUT-03
* **Pré-condições:** `[autenticado(Email), sessao_ativa(Email)]`
* **Pós-condições (Adições):** `[desconectado]`
* **Pós-condições (Remoções):** `[autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email)]`

```prolog
operador(fazer_logout(Email),
    [autenticado(Email), sessao_ativa(Email)],
    [desconectado],
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email)]
).
```

---

## 2. Operadores do Módulo de Gestão de Usuários e RBAC (USR)

### 2.1. Operador: `verificar_status_pendente(Email)`
* **História de Uso Referenciada:** US-USR-01
* **Pré-condições:** `[autenticado(Email), papel(Email, unassigned)]`
* **Pós-condições (Adições):** `[tela_ativa(Email, waiting), acesso_bloqueado(Email)]`
* **Pós-condições (Remoções):** `[tela_ativa(Email, transactions), tela_ativa(Email, dashboard)]`

```prolog
operador(verificar_status_pendente(Email),
    [autenticado(Email), papel(Email, unassigned)],
    [tela_ativa(Email, waiting), acesso_bloqueado(Email)],
    [tela_ativa(Email, transactions), tela_ativa(Email, dashboard)]
).
```

### 2.2. Operador: `alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel)`
* **História de Uso Referenciada:** US-USR-02
* **Pré-condições:** `[autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAntigo)]`
* **Pós-condições (Adições):** `[papel(Alvo, NovoPapel), permissao_operacional(Alvo), tela_ativa(Alvo, transactions)]`
* **Pós-condições (Remoções):** `[papel(Alvo, PapelAntigo)]`

```prolog
operador(alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel),
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAntigo)],
    [papel(Alvo, NovoPapel), permissao_operacional(Alvo), tela_ativa(Alvo, transactions)],
    [papel(Alvo, PapelAntigo)]
).
```

### 2.3. Operador: `excluir_usuario(Admin, Alvo, PapelAlvo)`
* **História de Uso Referenciada:** US-USR-03
* **Pré-condições:** `[autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAlvo)]`
* **Pós-condições (Adições):** `[usuario_excluido(Alvo)]`
* **Pós-condições (Remoções):** `[usuario_registrado(Alvo), papel(Alvo, PapelAlvo)]`

```prolog
operador(excluir_usuario(Admin, Alvo, PapelAlvo),
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAlvo)],
    [usuario_excluido(Alvo)],
    [usuario_registrado(Alvo), papel(Alvo, PapelAlvo)]
).
```

---

## 3. Operadores do Módulo de Gestão de Transações (TRN)

### 3.1. Operador: `criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data)`
* **História de Uso Referenciada:** US-TRN-01
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)]`
* **Pós-condições (Adições):** `[transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data), resumo_desatualizado(Usuario)]`
* **Pós-condições (Remoções):** `[]`

```prolog
operador(criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data),
    [autenticado(Usuario), permissao_operacional(Usuario), dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)],
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data), resumo_desatualizado(Usuario)],
    []
).
```

### 3.2. Operador: `consultar_resumo_transacoes(Usuario)`
* **História de Uso Referenciada:** US-TRN-02
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), resumo_desatualizado(Usuario)]`
* **Pós-condições (Adições):** `[resumo_atualizado(Usuario)]`
* **Pós-condições (Remoções):** `[resumo_desatualizado(Usuario)]`

```prolog
operador(consultar_resumo_transacoes(Usuario),
    [autenticado(Usuario), permissao_operacional(Usuario), resumo_desatualizado(Usuario)],
    [resumo_atualizado(Usuario)],
    [resumo_desatualizado(Usuario)]
).
```

### 3.3. Operador: `atualizar_transacao(Usuario, Id, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)`
* **História de Uso Referenciada:** US-TRN-03
* **Pré-condições:** `[autenticado(Usuario), transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga), dados_transacao_validos(NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)]`
* **Pós-condições (Adições):** `[transacao(Id, Usuario, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData), resumo_desatualizado(Usuario)]`
* **Pós-condições (Remoções):** `[transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)]`

```prolog
operador(atualizar_transacao(Usuario, Id, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData),
    [autenticado(Usuario), transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga), dados_transacao_validos(NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)],
    [transacao(Id, Usuario, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData), resumo_desatualizado(Usuario)],
    [transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)]
).
```

### 3.4. Operador: `excluir_transacao(Usuario, Id)`
* **História de Uso Referenciada:** US-TRN-04
* **Pré-condições:** `[autenticado(Usuario), transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]`
* **Pós-condições (Adições):** `[transacao_removida(Id, Usuario), resumo_desatualizado(Usuario)]`
* **Pós-condições (Remoções):** `[transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]`

```prolog
operador(excluir_transacao(Usuario, Id),
    [autenticado(Usuario), transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)],
    [transacao_removida(Id, Usuario), resumo_desatualizado(Usuario)],
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]
).
```

### 3.5. Operador: `filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca)`
* **História de Uso Referenciada:** US-TRN-05
* **Pré-condições:** `[autenticado(Usuario), tela_ativa(Usuario, transactions)]`
* **Pós-condições (Adições):** `[filtro_ativo(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca), lista_filtrada(Usuario)]`
* **Pós-condições (Remoções):** `[filtro_anterior(Usuario)]`

```prolog
operador(filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca),
    [autenticado(Usuario), tela_ativa(Usuario, transactions)],
    [filtro_ativo(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca), lista_filtrada(Usuario)],
    [filtro_anterior(Usuario)]
).
```

### 3.6. Operador: `cancelar_edicao_formulario(Usuario, Modal)`
* **História de Uso Referenciada:** US-TRN-06
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, transactions)]`
* **Pós-condições (Adições):** `[modal_fechado(Usuario, Modal), formulario_limpo(Usuario, Modal)]`
* **Pós-condições (Remoções):** `[]`

```prolog
operador(cancelar_edicao_formulario(Usuario, Modal),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, transactions)],
    [modal_fechado(Usuario, Modal), formulario_limpo(Usuario, Modal)],
    []
).
```

---

## 4. Operadores do Módulo de Dashboard Analítico (DSH)

### 4.1. Operador: `consultar_metricas_dashboard(Usuario, Ano)`
* **História de Uso Referenciada:** US-DSH-01
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard)]`
* **Pós-condições (Adições):** `[dashboard_carregado(Usuario, Ano), resumo_anual(Usuario, Ano)]`
* **Pós-condições (Remoções):** `[dashboard_desatualizado(Usuario)]`

```prolog
operador(consultar_metricas_dashboard(Usuario, Ano),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard)],
    [dashboard_carregado(Usuario, Ano), resumo_anual(Usuario, Ano)],
    [dashboard_desatualizado(Usuario)]
).
```

### 4.2. Operador: `alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo)`
* **História de Uso Referenciada:** US-DSH-02
* **Pré-condições:** `[autenticado(Usuario), tela_ativa(Usuario, dashboard), modo_grafico(Usuario, ModoAnterior)]`
* **Pós-condições (Adições):** `[modo_grafico(Usuario, NovoModo)]`
* **Pós-condições (Remoções):** `[modo_grafico(Usuario, ModoAnterior)]`

```prolog
operador(alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo),
    [autenticado(Usuario), tela_ativa(Usuario, dashboard), modo_grafico(Usuario, ModoAnterior)],
    [modo_grafico(Usuario, NovoModo)],
    [modo_grafico(Usuario, ModoAnterior)]
).
```

### 4.3. Operador: `obter_cotacoes_cambio(Usuario, Moeda1, Moeda2)`
* **História de Uso Referenciada:** US-DSH-03
* **Pré-condições:** `[autenticado(Usuario), tela_ativa(Usuario, dashboard)]`
* **Pós-condições (Adições):** `[cotacao_disponivel(Moeda1), cotacao_disponivel(Moeda2)]`
* **Pós-condições (Remoções):** `[cotacao_pendente(Usuario)]`

```prolog
operador(obter_cotacoes_cambio(Usuario, Moeda1, Moeda2),
    [autenticado(Usuario), tela_ativa(Usuario, dashboard)],
    [cotacao_disponivel(Moeda1), cotacao_disponivel(Moeda2)],
    [cotacao_pendente(Usuario)]
).
```

---

## 5. Operadores do Módulo de Configurações e Internacionalização (CFG)

### 5.1. Operador: `alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores)`
* **História de Uso Referenciada:** US-CFG-01
* **Pré-condições:** `[autenticado(Usuario), tela_ativa(Usuario, settings)]`
* **Pós-condições (Adições):** `[tema_ativo(Usuario, ModoEscuro), paleta_ativa(Usuario, PaletaCores)]`
* **Pós-condições (Remoções):** `[tema_anterior(Usuario), paleta_anterior(Usuario)]`

```prolog
operador(alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores),
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    [tema_ativo(Usuario, ModoEscuro), paleta_ativa(Usuario, PaletaCores)],
    [tema_anterior(Usuario), paleta_anterior(Usuario)]
).
```

### 5.2. Operador: `configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma)`
* **História de Uso Referenciada:** US-CFG-02
* **Pré-condições:** `[autenticado(Usuario), tela_ativa(Usuario, settings)]`
* **Pós-condições (Adições):** `[moeda_padrao(Usuario, NovaMoeda), idioma_sistema(Usuario, NovoIdioma)]`
* **Pós-condições (Remoções):** `[moeda_anterior(Usuario), idioma_anterior(Usuario)]`

```prolog
operador(configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma),
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    [moeda_padrao(Usuario, NovaMoeda), idioma_sistema(Usuario, NovoIdioma)],
    [moeda_anterior(Usuario), idioma_anterior(Usuario)]
).
```

---

## 6. Operadores do Módulo de Cartões de Crédito e Faturas (CRD)

### 6.1. Operador: `criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento)`
* **História de Uso Referenciada:** US-CRD-01
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), dados_fatura_validos(Desc, Vencimento)]`
* **Pós-condições (Adições):** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0), faturas_desatualizadas(Usuario)]`
* **Pós-condições (Remoções):** `[]`

```prolog
operador(criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento),
    [autenticado(Usuario), permissao_operacional(Usuario), dados_fatura_validos(Desc, Vencimento)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0), faturas_desatualizadas(Usuario)],
    []
).
```

### 6.2. Operador: `consultar_faturas_cartao(Usuario)`
* **História de Uso Referenciada:** US-CRD-02
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, credit_cards), faturas_desatualizadas(Usuario)]`
* **Pós-condições (Adições):** `[faturas_atualizadas(Usuario)]`
* **Pós-condições (Remoções):** `[faturas_desatualizadas(Usuario)]`

```prolog
operador(consultar_faturas_cartao(Usuario),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, credit_cards), faturas_desatualizadas(Usuario)],
    [faturas_atualizadas(Usuario)],
    [faturas_desatualizadas(Usuario)]
).
```

### 6.3. Operador: `alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus)`
* **História de Uso Referenciada:** US-CRD-03
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]`
* **Pós-condições (Adições):** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)]`
* **Pós-condições (Remoções):** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]`

```prolog
operador(alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]
).
```

### 6.4. Operador: `excluir_fatura_cartao(Usuario, FaturaId)`
* **História de Uso Referenciada:** US-CRD-04
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]`
* **Pós-condições (Adições):** `[fatura_removida(FaturaId, Usuario), faturas_desatualizadas(Usuario)]`
* **Pós-condições (Remoções):** `[fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]`

```prolog
operador(excluir_fatura_cartao(Usuario, FaturaId),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)],
    [fatura_removida(FaturaId, Usuario), faturas_desatualizadas(Usuario)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]
).
```

### 6.5. Operador: `lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data)`
* **História de Uso Referenciada:** US-CRD-05
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), dados_gasto_validos(Desc, Valor, Cat, Data)]`
* **Pós-condições (Adições):** `[gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)]`
* **Pós-condições (Remoções):** `[fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]`

```prolog
operador(lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), dados_gasto_validos(Desc, Valor, Cat, Data)],
    [gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)],
    [fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]
).
```

### 6.6. Operador: `excluir_gasto_fatura(Usuario, FaturaId, GastoId, Valor)`
* **História de Uso Referenciada:** US-CRD-06
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data)]`
* **Pós-condições (Adições):** `[gasto_removido(GastoId, FaturaId), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)]`
* **Pós-condições (Remoções):** `[gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]`

```prolog
operador(excluir_gasto_fatura(Usuario, FaturaId, GastoId, Valor),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data)],
    [gasto_removido(GastoId, FaturaId), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)],
    [gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]
).
```

### 6.7. Operador: `apropriar_faturas_dashboard(Usuario, Ano)`
* **História de Uso Referenciada:** US-CRD-07
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard), faturas_atualizadas(Usuario)]`
* **Pós-condições (Adições):** `[dashboard_com_cartao_consolidado(Usuario, Ano)]`
* **Pós-condições (Remoções):** `[dashboard_desatualizado(Usuario)]`

```prolog
operador(apropriar_faturas_dashboard(Usuario, Ano),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard), faturas_atualizadas(Usuario)],
    [dashboard_com_cartao_consolidado(Usuario, Ano)],
    [dashboard_desatualizado(Usuario)]
).
```

---

## 7. Operador Auxiliar de Navegação (NAV)

### 6.1. Operador: `navegar_para_tela(Usuario, TelaOrigem, TelaDestino)`
* **História de Uso Referenciada:** Operador de Suporte Transversal
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, TelaOrigem)]`
* **Pós-condições (Adições):** `[tela_ativa(Usuario, TelaDestino)]`
* **Pós-condições (Remoções):** `[tela_ativa(Usuario, TelaOrigem)]`

```prolog
operador(navegar_para_tela(Usuario, TelaOrigem, TelaDestino),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, TelaOrigem)],
    [tela_ativa(Usuario, TelaDestino)],
    [tela_ativa(Usuario, TelaOrigem)]
).
```

---

## 8. Operadores do Módulo de Recepção, Navegação e Homepage (HOM)

### 8.1. Operador: `acessar_homepage(Usuario, Papel)`
* **História de Uso Referenciada:** US-HOM-01
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), papel(Usuario, Papel)]`
* **Pós-condições (Adições):** `[tela_ativa(Usuario, homepage), saudacao_exibida(Usuario), cards_funcionais_visiveis(Usuario, Papel), atalho_disponivel(Usuario, dashboard), atalho_disponivel(Usuario, transacoes), atalho_disponivel(Usuario, cartoes_credito), atalho_disponivel(Usuario, configuracoes)]`
* **Pós-condições (Remoções):** `[tela_ativa(Usuario, TelaAnterior)]`

```prolog
operador(acessar_homepage(Usuario, Papel),
    [autenticado(Usuario), permissao_operacional(Usuario), papel(Usuario, Papel)],
    [tela_ativa(Usuario, homepage), saudacao_exibida(Usuario), cards_funcionais_visiveis(Usuario, Papel), atalho_disponivel(Usuario, dashboard), atalho_disponivel(Usuario, transacoes), atalho_disponivel(Usuario, cartoes_credito), atalho_disponivel(Usuario, configuracoes)],
    [tela_ativa(Usuario, TelaAnterior)]
).
```

### 8.2. Operador: `navegar_menu_lateral(Usuario, Origem, Destino)`
* **História de Uso Referenciada:** US-HOM-02
* **Pré-condições:** `[autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, Origem), item_menu_autorizado(Usuario, Destino)]`
* **Pós-condições (Adições):** `[tela_ativa(Usuario, Destino), item_menu_ativo(Destino)]`
* **Pós-condições (Remoções):** `[tela_ativa(Usuario, Origem), item_menu_ativo(Origem)]`

```prolog
operador(navegar_menu_lateral(Usuario, Origem, Destino),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, Origem), item_menu_autorizado(Usuario, Destino)],
    [tela_ativa(Usuario, Destino), item_menu_ativo(Destino)],
    [tela_ativa(Usuario, Origem), item_menu_ativo(Origem)]
).
```
