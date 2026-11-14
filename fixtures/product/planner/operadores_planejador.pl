% ==============================================================================
% OPERADORES STRIPS PARA O PLANEADOR PROLOG - MONETIZAI (FINANCE APP)
% Gerado e Revisado a partir das Historias de Uso e Requisitos do Sistema
% ==============================================================================

:- dynamic autenticado/1.
:- dynamic desconectado/0.
:- dynamic sessao_ativa/1.
:- dynamic token_acesso_valido/1.
:- dynamic token_expirado/1.
:- dynamic usuario_registrado/1.
:- dynamic usuario_excluido/1.
:- dynamic papel/2.
:- dynamic permissao_operacional/1.
:- dynamic tela_ativa/2.
:- dynamic acesso_bloqueado/1.
:- dynamic transacao/8.
:- dynamic transacao_removida/2.
:- dynamic resumo_atualizado/1.
:- dynamic resumo_desatualizado/1.
:- dynamic filtro_ativo/6.
:- dynamic lista_filtrada/1.
:- dynamic filtro_anterior/1.
:- dynamic modal_fechado/2.
:- dynamic formulario_limpo/2.
:- dynamic dashboard_carregado/2.
:- dynamic dashboard_desatualizado/1.
:- dynamic resumo_anual/2.
:- dynamic modo_grafico/2.
:- dynamic cotacao_disponivel/1.
:- dynamic cotacao_pendente/1.
:- dynamic tema_ativo/2.
:- dynamic tema_anterior/1.
:- dynamic paleta_ativa/2.
:- dynamic paleta_anterior/1.
:- dynamic moeda_padrao/2.
:- dynamic moeda_anterior/1.
:- dynamic idioma_sistema/2.
:- dynamic idioma_anterior/1.
:- dynamic fatura_cartao/6.
:- dynamic fatura_removida/2.
:- dynamic gasto_cartao/7.
:- dynamic gasto_removido/2.
:- dynamic faturas_atualizadas/1.
:- dynamic faturas_desatualizadas/1.
:- dynamic dashboard_com_cartao_consolidado/2.
:- dynamic saudacao_exibida/1.
:- dynamic cards_funcionais_visiveis/2.
:- dynamic atalho_disponivel/2.
:- dynamic item_menu_ativo/1.
:- dynamic item_menu_autorizado/2.

% ------------------------------------------------------------------------------
% Modulo 1: Autenticacao e Sessao (AUT)
% ------------------------------------------------------------------------------

% US-AUT-01: Autenticacao Google
operador(autenticar_google(Email, Credencial),
    [desconectado, credencial_valida(Credencial), email_credencial(Credencial, Email)],
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email), usuario_registrado(Email), papel(Email, unassigned)],
    [desconectado]
).

% US-AUT-02: Renovacao de Token JWT
operador(renovar_token_jwt(Email, RefreshToken),
    [autenticado(Email), token_expirado(Email), refresh_token_valido(Email, RefreshToken)],
    [token_acesso_valido(Email)],
    [token_expirado(Email)]
).

% US-AUT-03: Logout
operador(fazer_logout(Email),
    [autenticado(Email), sessao_ativa(Email)],
    [desconectado],
    [autenticado(Email), sessao_ativa(Email), token_acesso_valido(Email)]
).

% ------------------------------------------------------------------------------
% Modulo 2: Gestao de Usuarios e RBAC (USR)
% ------------------------------------------------------------------------------

% US-USR-01: Bloqueio de Usuario Pendente
operador(verificar_status_pendente(Email),
    [autenticado(Email), papel(Email, unassigned)],
    [tela_ativa(Email, waiting), acesso_bloqueado(Email)],
    [tela_ativa(Email, transactions), tela_ativa(Email, dashboard)]
).

% US-USR-02: Alteracao de Papel de Usuario
operador(alterar_papel_usuario(Admin, Alvo, PapelAntigo, NovoPapel),
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAntigo)],
    [papel(Alvo, NovoPapel), permissao_operacional(Alvo), tela_ativa(Alvo, transactions)],
    [papel(Alvo, PapelAntigo)]
).

% US-USR-03: Exclusao de Usuario
operador(excluir_usuario(Admin, Alvo, PapelAlvo),
    [autenticado(Admin), papel(Admin, admin), usuario_registrado(Alvo), papel(Alvo, PapelAlvo)],
    [usuario_excluido(Alvo)],
    [usuario_registrado(Alvo), papel(Alvo, PapelAlvo)]
).

% ------------------------------------------------------------------------------
% Modulo 3: Gestao de Transacoes (TRN)
% ------------------------------------------------------------------------------

% US-TRN-01: Criacao de Transacao
operador(criar_transacao(Usuario, Id, Desc, Valor, Tipo, Cat, SubCat, Data),
    [autenticado(Usuario), permissao_operacional(Usuario), dados_transacao_validos(Desc, Valor, Tipo, Cat, SubCat, Data)],
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data), resumo_desatualizado(Usuario)],
    []
).

% US-TRN-02: Consulta de Resumo Contabil
operador(consultar_resumo_transacoes(Usuario),
    [autenticado(Usuario), permissao_operacional(Usuario), resumo_desatualizado(Usuario)],
    [resumo_atualizado(Usuario)],
    [resumo_desatualizado(Usuario)]
).

% US-TRN-03: Atualizacao de Transacao
operador(atualizar_transacao(Usuario, Id, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData),
    [autenticado(Usuario), transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga), dados_transacao_validos(NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData)],
    [transacao(Id, Usuario, NovaDesc, NovoValor, NovoTipo, NovaCat, NovaSubCat, NovaData), resumo_desatualizado(Usuario)],
    [transacao(Id, Usuario, DescAntiga, ValorAntigo, TipoAntigo, CatAntiga, SubCatAntiga, DataAntiga)]
).

% US-TRN-04: Exclusao de Transacao
operador(excluir_transacao(Usuario, Id),
    [autenticado(Usuario), transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)],
    [transacao_removida(Id, Usuario), resumo_desatualizado(Usuario)],
    [transacao(Id, Usuario, Desc, Valor, Tipo, Cat, SubCat, Data)]
).

% US-TRN-05: Filtragem de Transacoes
operador(filtrar_transacoes(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca),
    [autenticado(Usuario), tela_ativa(Usuario, transactions)],
    [filtro_ativo(Usuario, TipoFiltro, AnoFiltro, CatFiltro, SubCatFiltro, TermoBusca), lista_filtrada(Usuario)],
    [filtro_anterior(Usuario)]
).

% US-TRN-06: Cancelamento de Formulario Sujo
operador(cancelar_edicao_formulario(Usuario, Modal),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, transactions)],
    [modal_fechado(Usuario, Modal), formulario_limpo(Usuario, Modal)],
    []
).

% ------------------------------------------------------------------------------
% Modulo 4: Dashboard Analitico (DSH)
% ------------------------------------------------------------------------------

% US-DSH-01: Consulta de Metricas do Dashboard
operador(consultar_metricas_dashboard(Usuario, Ano),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard)],
    [dashboard_carregado(Usuario, Ano), resumo_anual(Usuario, Ano)],
    [dashboard_desatualizado(Usuario)]
).

% US-DSH-02: Alternancia de Series do Grafico
operador(alternar_visualizacao_grafico(Usuario, ModoAnterior, NovoModo),
    [autenticado(Usuario), tela_ativa(Usuario, dashboard), modo_grafico(Usuario, ModoAnterior)],
    [modo_grafico(Usuario, NovoModo)],
    [modo_grafico(Usuario, ModoAnterior)]
).

% US-DSH-03: Obter Cotacoes de Cambio
operador(obter_cotacoes_cambio(Usuario, Moeda1, Moeda2),
    [autenticado(Usuario), tela_ativa(Usuario, dashboard)],
    [cotacao_disponivel(Moeda1), cotacao_disponivel(Moeda2)],
    [cotacao_pendente(Usuario)]
).

% ------------------------------------------------------------------------------
% Modulo 5: Configuracoes e Internacionalizacao (CFG)
% ------------------------------------------------------------------------------

% US-CFG-01: Alternar Tema de Aparencia
operador(alternar_tema_aparencia(Usuario, ModoEscuro, PaletaCores),
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    [tema_ativo(Usuario, ModoEscuro), paleta_ativa(Usuario, PaletaCores)],
    [tema_anterior(Usuario), paleta_anterior(Usuario)]
).

% US-CFG-02: Configurar Moeda e Idioma
operador(configurar_moeda_idioma(Usuario, NovaMoeda, NovoIdioma),
    [autenticado(Usuario), tela_ativa(Usuario, settings)],
    [moeda_padrao(Usuario, NovaMoeda), idioma_sistema(Usuario, NovoIdioma)],
    [moeda_anterior(Usuario), idioma_anterior(Usuario)]
).

% ------------------------------------------------------------------------------
% Modulo 6: Gestao de Cartoes de Credito e Faturas (CRD)
% ------------------------------------------------------------------------------

% US-CRD-01: Criar Fatura de Cartao
operador(criar_fatura_cartao(Usuario, FaturaId, Desc, Vencimento),
    [autenticado(Usuario), permissao_operacional(Usuario), dados_fatura_validos(Desc, Vencimento)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, pendente, 0.0), faturas_desatualizadas(Usuario)],
    []
).

% US-CRD-02: Consultar Faturas de Cartao
operador(consultar_faturas_cartao(Usuario),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, credit_cards), faturas_desatualizadas(Usuario)],
    [faturas_atualizadas(Usuario)],
    [faturas_desatualizadas(Usuario)]
).

% US-CRD-03: Alternar Status de Liquidacao da Fatura
operador(alternar_status_fatura(Usuario, FaturaId, StatusAntigo, NovoStatus),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, NovoStatus, Total)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, StatusAntigo, Total)]
).

% US-CRD-04: Excluir Fatura de Cartao
operador(excluir_fatura_cartao(Usuario, FaturaId),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)],
    [fatura_removida(FaturaId, Usuario), faturas_desatualizadas(Usuario)],
    [fatura_cartao(FaturaId, Usuario, Desc, Vencimento, Status, Total)]
).

% US-CRD-05: Lancar Gasto na Fatura
operador(lancar_gasto_fatura(Usuario, FaturaId, GastoId, Desc, Valor, Cat, Data),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), dados_gasto_validos(Desc, Valor, Cat, Data)],
    [gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)],
    [fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]
).

% US-CRD-06: Excluir Gasto da Fatura
operador(excluir_gasto_fatura(Usuario, FaturaId, GastoId, Valor),
    [autenticado(Usuario), permissao_operacional(Usuario), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo), gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data)],
    [gasto_removido(GastoId, FaturaId), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalNovo), faturas_desatualizadas(Usuario)],
    [gasto_cartao(GastoId, FaturaId, Usuario, Desc, Valor, Cat, Data), fatura_cartao(FaturaId, Usuario, FDesc, Vencimento, Status, TotalAntigo)]
).

% US-CRD-07: Apropriar Faturas no Dashboard (Regime M+1)
operador(apropriar_faturas_dashboard(Usuario, Ano),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, dashboard), faturas_atualizadas(Usuario)],
    [dashboard_com_cartao_consolidado(Usuario, Ano)],
    [dashboard_desatualizado(Usuario)]
).

% ------------------------------------------------------------------------------
% Modulo Auxiliar: Navegacao entre Telas da Interface
% ------------------------------------------------------------------------------

operador(navegar_para_tela(Usuario, TelaOrigem, TelaDestino),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, TelaOrigem)],
    [tela_ativa(Usuario, TelaDestino)],
    [tela_ativa(Usuario, TelaOrigem)]
).

% ------------------------------------------------------------------------------
% Modulo 7: Recepcao, Navegacao e Homepage (HOM)
% ------------------------------------------------------------------------------

% US-HOM-01: Acessar Homepage com Recepcao Customizada por Papel
operador(acessar_homepage(Usuario, Papel),
    [autenticado(Usuario), permissao_operacional(Usuario), papel(Usuario, Papel)],
    [tela_ativa(Usuario, homepage), saudacao_exibida(Usuario), cards_funcionais_visiveis(Usuario, Papel), atalho_disponivel(Usuario, dashboard), atalho_disponivel(Usuario, transacoes), atalho_disponivel(Usuario, cartoes_credito), atalho_disponivel(Usuario, configuracoes)],
    [tela_ativa(Usuario, TelaAnterior)]
).

% US-HOM-02: Navegar Menu Lateral com Ordenacao Estrita
operador(navegar_menu_lateral(Usuario, Origem, Destino),
    [autenticado(Usuario), permissao_operacional(Usuario), tela_ativa(Usuario, Origem), item_menu_autorizado(Usuario, Destino)],
    [tela_ativa(Usuario, Destino), item_menu_ativo(Destino)],
    [tela_ativa(Usuario, Origem), item_menu_ativo(Origem)]
).
