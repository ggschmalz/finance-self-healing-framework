# História de Uso: US-CFG-02 - Configuração Regional de Moeda e Internacionalização

## 1. Metadados
- **Módulo:** Módulo 5 - Customização, Preferências e Internacionalização (CFG)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CFG-03`, `RF-CFG-04`, `RF-CFG-05`, `RN-CFG-02`

## 2. Descrição Funcional
> **COMO UM** Usuário internacional ou habituado a outras moedas  
> **EU QUERO** Alterar o idioma da interface para Inglês e definir a moeda de exibição como Dólar ou Euro  
> **PARA QUE** Eu utilize o sistema em meu idioma nativo com meus valores expressos na minha moeda de referência.

## 3. Critérios de Aceitação
1. **Cenário 1: Troca de idioma para Inglês (en-US)**
   - **Dado que** a aplicação está em Português (`pt-BR`),
   - **Quando** o usuário altera o idioma para "English (United States)" no select `#language`,
   - **Então** o hook de internacionalização deve acionar `i18n.changeLanguage('en-US')`,
   - **E** todos os textos da interface (títulos, menus, botões, modais) devem mudar imediatamente para o inglês sem recarregar a página,
   - **E** a preferência deve ser salva no `localStorage` com a chave `language`.

2. **Cenário 2: Troca da moeda principal para Dólar (USD) ou Euro (EUR)**
   - **Dado que** o usuário seleciona a moeda "USD" no select `#currency`,
   - **Quando** ele navega para a tela de transações `/` ou para o dashboard `/dashboard`,
   - **Então** todos os valores monetários nos cards de resumo, tabelas e gráficos devem ser formatados com a moeda Dólar (`$`),
   - **E** a preferência deve ser persistida sob a chave `currency` no `localStorage`.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a página `/settings`.
2. No dropdown `#language`, selecionar a opção `"en-US"`.
3. Validar se o título da página muda para `"Settings"` e o menu lateral exibe `"Transactions"` e `"Reports"`.
4. No dropdown `#currency`, selecionar a opção `"USD"`.
5. Navegar de volta para a rota principal `/`.
6. Validar se o título exibido é `"Transactions"` e os cartões de resumo utilizam a formatação de moeda com símbolo `$`.
