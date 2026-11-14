# 🛡️ Mecanismo de Self-Healing e Orquestração Multiagente para Testes E2E

Documento técnico de arquitetura, estruturação, especificação de cenários de teste e diretrizes de implementação do mecanismo de **Self-Healing Multiagente (SMA)** integrado à pipeline de CI/CD (GitHub Actions) e ancorado na **Base da Verdade** (Requisitos, Histórias de Usuário e Formalização STRIPS).

---

## 📑 Sumário

1. [Visão Geral e Objetivos do Mecanismo](#-1-visão-geral-e-objetivos-do-mecanismo)
2. [Arquitetura e Fluxo de Execução no CI/CD](#-2-arquitetura-e-fluxo-de-execução-no-cicd)
3. [A Base da Verdade: Oráculo de Teste Formal](#-3-a-base-da-verdade-oráculo-de-teste-formal)
   - [Documento Mestre de Requisitos](#documento-mestre-de-requisitos)
   - [Histórias de Usuário e Critérios de Aceite](#histórias-de-usuário-e-critérios-de-aceite)
   - [Formalização STRIPS e Operadores de Transição](#formalização-strips-e-operadores-de-transição)
4. [Matriz de Decisão: Falha de Script vs. Bug Real](#-4-matriz-de-decisão-falha-de-script-vs-bug-real)
5. [Simulação Detalhada dos 3 Cenários Hipotéticos](#-5-simulação-detalhada-dos-3-cenários-hipotéticos)
   - [Cenário 1: Bug Real na Interface (Falha de Sistema - Não Autocurável)](#cenário-1-bug-real-na-interface-falha-de-sistema---não-autocurável)
   - [Cenário 2: Melhoria / Refatoração de Interface (Falha de Script - Autocurável)](#cenário-2-melhoria--refatoração-de-interface-falha-de-script---autocurável)
   - [Cenário 3: Funcionalidade Parcial com Casos Mistos (Cura + Alerta de Regressão)](#cenário-3-funcionalidade-parcial-com-casos-mistos-cura--alerta-de-regressão)
6. [Pormenores Técnicos de Implementação](#-6-pormenores-técnicos-de-implementação)
   - [Ingestão Dinâmica de Contexto no `AnalystAgent`](#1-ingestão-dinâmica-de-contexto-no-analystagent)
   - [Guardrails Estáticos no `VerifierAgent`](#2-guardrails-estáticos-no-verifieragent)
   - [Integração Nativa com GitHub Actions (`$GITHUB_STEP_SUMMARY`)](#3-integração-nativa-com-github-actions-github_step_summary)
   - [Gestão Atômica de Branches e Idempotência](#4-gestão-atômica-de-branches-e-idempotência)
7. [Plano de Execução e Próximos Passos](#-7-plano-de-execução-e-próximos-passos)

---

## 🎯 1. Visão Geral e Objetivos do Mecanismo

Os testes automatizados end-to-end (E2E) com Playwright validam o comportamento da aplicação a partir da perspectiva do usuário. No entanto, pipelines de integração contínua frequentemente sofrem com a **fragilidade de testes** (*test flakiness*), especialmente decorrente de pequenas alterações cosméticas ou estruturais no DOM (mutação de classes, alteração de IDs ou hierarquias de elementos).

O objetivo deste mecanismo é:
1. **Eliminar Falsos-Negativos:** Autocorrigir seletores e fluxos de teste desatualizados em decorrência de melhorias de interface legítimas.
2. **Impedir Falsos-Positivos:** Não alterar nem afrouxar scripts de teste quando a falha for provocada por uma regressão ou bug funcional real na aplicação.
3. **Triagem Baseada em Especificações Formais:** Confrontar toda falha contra a base da verdade (Requisitos, Histórias de Usuário e Operadores STRIPS) para diagnosticar de forma precisa a causa-raiz do problema.
4. **Resolução Autônoma:** Em caso de falha de script, orquestrar subagentes especializados (Analista, Desenvolvedor/Healer, Revisor/Verifier) para debugar, gerar patch, validar contra guardrails e submeter commit/Pull Request automaticamente.
5. **Observabilidade e Rastreabilidade Total:** Gerar relatórios claros e estruturados no log do GitHub Actions explicando onde, como e por que cada falha ocorreu.

---

## 🏛️ 2. Arquitetura e Fluxo de Execução no CI/CD

O ciclo de vida do self-healing é acionado sob demanda durante o estágio de testes da pipeline.

```mermaid
flowchart TD
    A["Merge / Push no Repositório (main / develop)"] --> B["GitHub Actions: Setup & Testes E2E (Playwright)"]
    B --> C{"Suíte Passou 100%?"}
    
    C -->|"Sim (Green)"| D["✅ Pipeline segue: Build, Push da Imagem e Deploy"]
    
    C -->|"Não (Falha)"| E["🤖 Invocação do Orquestrador de Self-Healing"]
    
    subgraph Orquestracao ["Sistema Multiagentes & Oráculo de Teste"]
        E --> F["🔍 1. AnalystAgent (Triagem & Ground Truth Matcher)"]
        F --> G["📚 Consulta Base da Verdade:<br/>• Requisitos Mestres<br/>• Histórias de Usuário (Critérios de Aceite)<br/>• Operadores STRIPS (Pré/Pós-condições)"]
        
        G --> H{"Classificação da Causa Raiz"}
        
        H -->|"BUG REAL DA UI / REGRESSÃO"| I["🛑 Interromper Ciclo de Cura"]
        I --> J["📝 Gerar Relatório de Triagem Explicativo:<br/>Onde, Como e Por que falhou vs Base da Verdade"]
        J --> K["❌ Falhar Job no GitHub Actions ($GITHUB_STEP_SUMMARY)"]
        
        H -->|"FALHA DE SCRIPT / DOM OUTDATED"| L["🛠️ 2. HealerAgent (Síntese de Correção)"]
        L --> M["Geração de patch semântico no Page Object / Spec"]
        M --> N["🛡️ 3. VerifierAgent (Auditoria & Execução Empírica)"]
        N --> O{"Guardrails estáticos OK e<br/>Playwright passou no retry?"}
        
        O -->|"Não (Tentativas < Max)"| L
        O -->|"Não (Tentativas esgotadas)"| J
        O -->|"Sim (Aprovado)"| P["📦 GitManager: Commit na branch / Abrir PR"]
        P --> Q["🔄 Re-executar job ou prosseguir pipeline"]
    end
    
    K --> R["Relatório publicado nos logs e alertas de CI"]
    Q --> D
```

---

## 📚 3. A Base da Verdade: Oráculo de Teste Formal

Para que o agente decida sem ambiguidades se deve intervir no script ou apontar um bug de produto, ele consulta três camadas de verdade contidas no repositório (`finance-app-product/Fase 1`):

### Documento Mestre de Requisitos
- Define regras de domínio invioláveis (ex: cálculos matemáticos de saldo, validações de campos obrigatórios, regras de expiração de token).
- Se o teste reflete fielmente o requisito e a UI não o cumpre, a falha é categorizada como **Bug de Requisito**.

### Histórias de Usuário e Critérios de Aceite
- Estruturadas em formato BDD (*Given-When-Then*).
- Descrevem a jornada do usuário, mensagens textuais esperadas, visibilidade de modais e transições esperadas de interface.

### Formalização STRIPS e Operadores de Transição
Cada funcionalidade é formalizada matematicamente como um operador de planejamento:
$$\text{Operador}(a) = \langle \text{Pre}(a), \text{Add}(a), \text{Del}(a) \rangle$$
- **$\text{Pre}(a)$ (Pré-condições):** Predicados que devem ser verdadeiros antes da ação (ex: `autenticado(usuario)`, `saldo_suficiente(conta)`).
- **$\text{Add}(a)$ (Adições / Pós-condições):** Novos fatos inseridos no mundo após a ação bem-sucedida (ex: `transacao_registrada(id)`, `toast_exibido(sucesso)`).
- **$\text{Del}(a)$ (Exclusões):** Fatos invalidados após a ação (ex: `modal_aberto(true)`, `token_antigo()`).

**Regra de Ouro da Triagem:**
> Se o teste executou a ação $a$ com todas as pré-condições $\text{Pre}(a)$ satisfeitas, mas os efeitos $\text{Add}(a)$ ou $\text{Del}(a)$ não se manifestaram na aplicação, **a falha é do sistema, nunca do script de teste**.

---

## ⚖️ 4. Matriz de Decisão: Falha de Script vs. Bug Real

| Vetor de Análise | Falha de Script (Autocurável) | Bug Real da Aplicação (Não Autocurável) |
| :--- | :--- | :--- |
| **Tipo de Erro Playwright** | `TimeoutError` procurando seletor CSS antigo; seletor não único; elemento obscurecido por novo container. | Asserção de valor falhou (`expect(val).toBe(...)`); ausência de toast obrigatório; status HTTP 500 no backend. |
| **Conformidade com a US** | O comportamento final pretendido pelo usuário ocorre na tela, mas o seletor mudou. | A ação não conclui o fluxo descrito nos critérios de aceite da User Story. |
| **Operador STRIPS** | O estado final adicionado ($\text{Add}$) existe na UI, mas com marcação DOM diferente. | O estado final ($\text{Add}$) não se concretizou (ex: item não salvo, saldo inalterado). |
| **Ação do SMA** | Disparar `HealerAgent` + `VerifierAgent`. | Abortar autocura, gerar relatório de triagem e falhar a pipeline. |
| **Destino do CI** | Criação de PR com a correção do seletor e aprovação do job. | Reprovação do job com marcação em `$GITHUB_STEP_SUMMARY`. |

---

## 🧪 5. Simulação Detalhada dos 3 Cenários Hipotéticos

### Cenário 1: Bug Real na Interface (Falha de Sistema - Não Autocurável)

* **Referência:** `STRIPS_US-AUT-03_fazer_logout.md` e `documento_mestre_de_requisitos.md`.
* **Descrição da Falha:** Uma regressão no front-end fez com que o botão "Sair" dispare o evento visual, mas o token de autenticação permanece gravado no `localStorage`, não redirecionando o navegador para a página de login.
* **Comportamento do Playwright:**
  ```typescript
  // tests/auth.spec.ts
  await authPage.clickLogout();
  await expect(page).toHaveURL(/.*\/login/); // Falha com Timeout 10000ms
  ```
* **Processamento do Sistema Multiagentes:**
  1. O `AnalystAgent` lê a stack trace e localiza a especificação `STRIPS_US-AUT-03`:
     - $\text{Pre}$: `autenticado(usuario)`
     - $\text{Ação}$: `fazer_logout()`
     - $\text{Add}$: `nao_autenticado(usuario)`, `tela_atual(login)`
     - $\text{Del}$: `autenticado(usuario)`
  2. O agente avalia que a ação de clique ocorreu com sucesso, mas a pós-condição formal `tela_atual(login)` não foi cumprida porque o router da aplicação falhou.
  3. **Diagnóstico emitido:**
     ```json
     {
       "failure_type": "SYSTEM_BUG",
       "confidence_score": 0.98,
       "specification": "STRIPS_US-AUT-03",
       "root_cause": "Ação de logout não removeu credencial nem realizou redirect de rota.",
       "action": "FAIL_PIPELINE"
     }
     ```
  4. **Ação do Orquestrador:** O `HealerAgent` **não é acionado**.
  5. **Resultado no GitHub Actions:** O job é encerrado com código 1 e emite no log:
     > 🛑 **FALHA CRÍTICA DE PRODUTO IDENTIFICADA (Não é erro de script)**  
     > **Módulo:** Autenticação / Logout  
     > **Evidência:** O teste esperava transição de estado para `/login`, mas a aplicação permaneceu em `/dashboard`.  
     > **Causa:** Regressão no handler de logout do frontend. O teste está correto e a build foi interrompida para proteger a produção.

---

### Cenário 2: Melhoria / Refatoração de Interface (Falha de Script - Autocurável)

* **Referência:** `STRIPS_US-CFG-01_alternar_tema_aparencia.md`.
* **Descrição da Mudança:** O time de engenharia substituiu o componente legado de alternância de tema por um componente semântico Radix UI:
  - *Antes:* `<button id="btn-theme-dark">Modo Escuro</button>`
  - *Depois:* `<button role="switch" aria-label="Alternar tema escuro" data-testid="theme-toggle">`
* **Comportamento do Playwright:**
  O arquivo `pages/SettingsPage.ts` tenta clicar em `#btn-theme-dark` e quebra por seletor inexistente.
* **Processamento do Sistema Multiagentes:**
  1. O `AnalystAgent` inspeciona o DOM renderizado na falha e a User Story correspondente.
  2. Constata que a funcionalidade de alternar tema continua ativa e presente na interface, tendo apenas modernizado o identificador do elemento.
  3. **Diagnóstico emitido:**
     ```json
     {
       "failure_type": "SCRIPT_DEFECT",
       "confidence_score": 0.96,
       "target_file": "pages/SettingsPage.ts",
       "root_cause": "Seletor '#btn-theme-dark' tornou-se obsoleto após refatoração acessível do botão.",
       "action": "HEAL_SCRIPT"
     }
     ```
  4. O `HealerAgent` gera o patch de autocura usando seletores recomendados pelo Playwright:
     ```typescript
     // pages/SettingsPage.ts (Versão Curada)
     this.darkModeToggle = page.getByRole('switch', { name: /alternar tema escuro|tema/i });
     ```
  5. O `VerifierAgent` checa as regras estáticas de integridade e reexecuta:
     ```bash
     npx playwright test tests/settings.spec.ts
     ```
     O teste é executado e **passa com 100% de sucesso**.
  6. O `GitManager` cria a branch `self-healing/settings-theme-toggle`, commita a alteração e abre o Pull Request com a documentação do patch.
  7. **Resultado no GitHub Actions:** A pipeline segue verde, sem interrupção do deploy.

---

### Cenário 3: Funcionalidade Parcial com Casos Mistos (Cura + Alerta de Regressão)

* **Referência:** `STRIPS_US-TRX-01_criar_transacao.md` e Regra de Negócio `RN-TRX-02` (Validação de Valor Negativo).
* **Descrição da Situação:**
  - **Subcaso 3.1 (Mudança de DOM legítima):** O campo de entrada "Descrição" foi renomeado de `input[name="desc"]` para um seletor acessível `getByLabel('Descrição da movimentação')`.
  - **Subcaso 3.2 (Regressão de Regra de Negócio):** O frontend deixou de validar valores `<= 0`, permitindo salvar transações com valor nulo sem disparar a mensagem de erro esperada `O valor deve ser maior que zero`.
* **Comportamento da Suíte de Testes:**
  - `transactions.spec.ts > deve cadastrar transacao com sucesso` falha no preenchimento da descrição.
  - `transactions.spec.ts > deve impedir transacao com valor invalido` falha pois a mensagem de validação não apareceu.
* **Processamento do Sistema Multiagentes:**
  1. **Para o Subcaso 3.1:**
     - `AnalystAgent` classifica como `SCRIPT_DEFECT`.
     - `HealerAgent` sintetiza a atualização do seletor em `pages/TransactionsPage.ts`.
     - `VerifierAgent` reexecuta e valida que o cadastro normal passou.
     - **Status:** Curado e versionado.
  2. **Para o Subcaso 3.2:**
     - `AnalystAgent` cruza com a regra `RN-TRX-02` e com o operador STRIPS de validação:
       - $\text{Pre}$: `valor <= 0`
       - $\text{Ação}$: `submeter_formulario()`
       - $\text{Add}$: `toast_erro("O valor deve ser maior que zero")`, `formulario_bloqueado(true)`
     - A aplicação não apresentou o toast e efetuou a submissão.
     - `AnalystAgent` classifica como `SYSTEM_BUG`.
     - O ciclo de autocura é **bloqueado para este teste**.
  3. **Resultado Consolidado na Pipeline:**
     - O script corrigido para o Subcaso 3.1 é preservado e submetido em commit.
     - A esteira de CI é **interrompida** devido à falha do Subcaso 3.2, com o log detalhado:
       > ⚠️ **RELATÓRIO MISTO DE EXECUÇÃO**  
       > 🟢 *Autocura aplicada com sucesso:* `pages/TransactionsPage.ts` adaptado ao novo padrão semântico de descrição.  
       > 🔴 *Regressão bloqueante detectada:* `RN-TRX-02` violada. Formulário aceitou valor `<= 0` sem validar. Build rejeitada.

---

## 🛠️ 6. Pormenores Técnicos de Implementação

Para que o framework em `finance-self-healing-framework` opere com este nível de fidelidade, implementam-se os seguintes componentes:

### 1. Ingestão Dinâmica de Contexto no `AnalystAgent`
O `AnalystAgent` recebe em seu contexto não apenas o stack trace do Playwright, mas os arquivos correspondentes da pasta `finance-app-product/Fase 1/`:
* Leitor indexador que relaciona o nome do teste (`auth.spec.ts`, `settings.spec.ts`, `transactions.spec.ts`) às respectivas histórias (`US-AUT`, `US-CFG`, `US-TRX`) e especificações STRIPS.
* Formato de retorno estrito em JSON (via function calling ou modo estruturado da LLM):
  ```json
  {
    "failure_type": "SCRIPT_DEFECT | SYSTEM_BUG",
    "confidence_score": 0.95,
    "target_file": "pages/SettingsPage.ts",
    "specification_reference": "STRIPS_US-CFG-01",
    "explanation": "Mudança visual documentada na US. O seletor foi alterado para Radix UI.",
    "action_required": "HEAL_SCRIPT | FAIL_PIPELINE"
  }
  ```

### 2. Guardrails Estáticos no `VerifierAgent`
Para evitar que a inteligência artificial "trapaceie" para fazer o teste passar a qualquer custo, o `VerifierAgent` executa auditoria estática via análise léxica / AST antes de autorizar a reexecução:
* **Proibição de Deleção de Asserções:** O diff gerado não pode conter exclusão ou comentário de linhas contendo `expect(...)`.
* **Proibição de Delays Arbitrários:** O patch não pode introduzir `page.waitForTimeout()`.
* **Restrição de Escopo:** O agente só tem autorização para modificar a camada de Page Objects (`pages/*.ts`) e seletores de interação, sendo vedada a alteração da lógica da asserção nas suítes (`tests/*.spec.ts`).

### 3. Integração Nativa com GitHub Actions (`$GITHUB_STEP_SUMMARY`)
Em ambiente de CI, o orquestrador detecta a presença da variável de ambiente `$GITHUB_STEP_SUMMARY` e gera um relatório Markdown rico renderizado diretamente na aba de execução do GitHub Actions:
* Resumo tabular com todos os testes executados.
* Identificação clara de testes curados versus testes falhados por bug funcional.
* Links diretos para os arquivos e linhas modificadas.

### 4. Gestão Atômica de Branches e Idempotência
* Ao curar um teste, o `GitManager` verifica se o pipeline está rodando no contexto de um Pull Request existente (`GITHUB_HEAD_REF`).
* Se estiver em um PR de feature, o commit de autocura pode ser injetado diretamente na branch do PR, evitando a poluição de branches órfãs e disparando o novo ciclo de validação automaticamente.
* Se estiver na branch `main` ou `develop`, uma branch dedicada de autocura (`self-healing/<spec>-<timestamp>`) é gerada e um PR é aberto para revisão humana do time de QA/Dev.

---

## 🚀 7. Plano de Execução e Próximos Passos

1. **Atualização do `AnalystAgent`:** Implementar o leitor de especificações da pasta `finance-app-product/Fase 1/` e o prompt estruturado com matriz de decisão.
2. **Atualização do `Orchestrator`:** Interromper imediatamente o loop de autocura caso o veredito do analista seja `SYSTEM_BUG`.
3. **Criação da Bateria de Testes dos 3 Cenários:** Implementar testes de validação automatizados no próprio framework para comprovar empiricamente a assertividade da classificação nos três cenários propostos.
4. **Validação na Pipeline:** Executar via `workflow_dispatch` no GitHub Actions para demonstrar a geração do relatório visual em `$GITHUB_STEP_SUMMARY`.
