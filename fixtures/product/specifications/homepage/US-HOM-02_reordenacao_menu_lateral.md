# História de Uso: US-HOM-02 - Padronização e Reordenação Estrita do Menu Lateral

## 1. Metadados
- **Módulo:** Módulo 7 - Recepção, Navegação e Homepage (HOM)
- **Prioridade:** Alta
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-HOM-04`, `RN-HOM-03`

## 2. Descrição Funcional
> **COMO UM** Usuário do sistema MonetizAI navegando entre diferentes áreas  
> **EU QUERO** Que o menu lateral de navegação (Sidebar) apresente os links em uma ordem visual estrita e hierárquica  
> **PARA QUE** Minha experiência de navegação seja previsível, fluida e consistente entre todas as telas da aplicação.

## 3. Critérios de Aceitação
1. **Cenário 1: Sequência estrita do menu lateral para perfil STANDARD**
   - **Dado que** um usuário com papel `STANDARD` está autenticado em qualquer tela da aplicação com o `Layout` renderizado,
   - **Quando** a lista de itens do menu lateral (`navItems`) é renderizada,
   - **Então** os links de navegação devem seguir exatamente a seguinte ordem top-down:
     1. **Página Inicial** (apontando para `/`),
     2. **Relatório** (apontando para `/dashboard`),
     3. **Transações** (apontando para `/transactions`),
     4. **Cartões de crédito** (apontando para `/credit-cards`),
     5. **Configurações** (apontando para `/settings`),
   - **E** o link para **Usuários** (`/users`) não deve ser renderizado na lista nem no DOM.

2. **Cenário 2: Sequência estrita do menu lateral para perfil ADMIN**
   - **Dado que** um usuário com papel `ADMIN` está autenticado,
   - **Quando** o menu lateral é renderizado,
   - **Então** os links de navegação devem seguir obrigatoriamente a ordem estrita de 6 itens:
     1. **Página Inicial** (apontando para `/`),
     2. **Relatório** (apontando para `/dashboard`),
     3. **Transações** (apontando para `/transactions`),
     4. **Cartões de crédito** (apontando para `/credit-cards`),
     5. **Usuários** (apontando para `/users`),
     6. **Configurações** (apontando para `/settings`).

3. **Cenário 3: Indicação visual do item ativo correspondente à rota atual**
   - **Dado que** o usuário navega para uma determinada rota (ex.: `/credit-cards`),
   - **Quando** a página é carregada,
   - **Então** o item do menu lateral correspondente a essa rota deve receber a estilização ativa (fundo destacado da cor da marca, texto com peso enfático e sombra indicativa),
   - **E** os demais itens devem permanecer com a estilização neutra inativa.

4. **Cenário 4: Manutenção da ordenação no menu mobile responsivo**
   - **Dado que** o usuário acessa o sistema através de uma resolução mobile ou abre o drawer lateral de navegação,
   - **Quando** a lista de navegação é exibida,
   - **Então** a mesma ordem sequencial obrigatória deve ser rigorosamente respeitada.

## 4. Passos de Teste (Setup Inicial)
1. Autenticar como usuário `STANDARD`.
2. Inspecionar os elementos de link dentro do container de navegação lateral `nav`.
3. Coletar a lista ordenada de textos/rótulos dos links renderizados.
4. Validar se a lista é exatamente: `['Página Inicial', 'Relatório', 'Transações', 'Cartões de crédito', 'Configurações']`.
5. Autenticar como usuário `ADMIN`.
6. Repetir a coleta dos itens do menu lateral.
7. Validar se a lista é exatamente: `['Página Inicial', 'Relatório', 'Transações', 'Cartões de crédito', 'Usuários', 'Configurações']`.
8. Clicar em cada link sequencialmente e validar a correspondência da URL e a ativação visual da classe de link ativo (`aria-current="page"` ou classe CSS de destaque).
