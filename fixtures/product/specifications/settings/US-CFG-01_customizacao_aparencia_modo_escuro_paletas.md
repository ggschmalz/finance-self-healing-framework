# História de Uso: US-CFG-01 - Customização de Aparência (Modo Escuro e Paletas)

## 1. Metadados
- **Módulo:** Módulo 5 - Customização, Preferências e Internacionalização (CFG)
- **Prioridade:** Média
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-CFG-01`, `RF-CFG-02`, `RF-CFG-05`, `RN-CFG-01`

## 2. Descrição Funcional
> **COMO UM** Usuário com preferências visuais ou atuando em ambiente com pouca luz  
> **EU QUERO** Alternar para o Modo Escuro e escolher uma paleta de cores personalizada  
> **PARA QUE** Minha experiência de uso seja visualmente confortável e alinhada ao meu gosto estético.

## 3. Critérios de Aceitação
1. **Cenário 1: Ativação do Modo Escuro**
   - **Dado que** o usuário está na tela `/settings`,
   - **Quando** ele clica no botão toggle do Dark Mode,
   - **Então** a classe `dark` deve ser adicionada à tag `<html>` e à tag `<body>`,
   - **E** a propriedade `localStorage.getItem('darkMode')` deve ser salva como `'true'`,
   - **E** as cores de fundo e textos de toda a aplicação devem adotar tons escuros do Tailwind CSS.

2. **Cenário 2: Seleção de Paleta de Cores (Ex.: Lavanda ou Verde)**
   - **Dado que** o usuário está na tela de configurações,
   - **Quando** ele clica na paleta "Lavanda",
   - **Então** a classe `palette-lavender` deve ser injetada no elemento raiz `<html>`,
   - **E** a cor de destaque da marca (`brand`) deve assumir tonalidades violetas.

3. **Cenário 3: Persistência após recarregamento da página**
   - **Dado que** o usuário configurou Modo Escuro e Paleta Lavanda,
   - **Quando** ele atualiza a página no navegador (F5),
   - **Então** o sistema deve ler os valores do `localStorage` e restaurar o Modo Escuro e a Paleta Lavanda sem piscar ou resetar para o tema claro.

## 4. Passos de Teste (Setup Inicial)
1. Navegar para a rota `/settings`.
2. Clicar no botão alternador de Dark Mode (localizado na seção Aparência, identificável por `button:has-text("SOL"), button:has-text("LUA")` ou `getByRole('button').filter({ hasText: /lua|sol/i })`).
3. Inspecionar o DOM e validar que o elemento `document.documentElement` contém a classe `dark`.
4. Clicar no botão da paleta `"LAVENDER"`.
5. Validar que `document.documentElement` contém a classe `palette-lavender`.
6. Recarregar o navegador (`reload`).
7. Confirmar que as classes `dark` e `palette-lavender` continuam ativas no elemento raiz.
