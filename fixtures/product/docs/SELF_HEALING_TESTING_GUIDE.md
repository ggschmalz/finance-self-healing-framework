# 🧪 Guia Prático de Execução e Validação: Framework Multiagente de Self-Healing

Este documento orienta o passo a passo completo para testar, validar e demonstrar o **`finance-self-healing-framework`**, sistema multiagente autônomo baseado em LLMs desenvolvido para detectar, diagnosticar e autocurar testes ponta a ponta (E2E) frágeis ou quebrados no Playwright.

---

## 🏛️ 1. Arquitetura do Sistema Multiagentes (SMA)

O ciclo de autocura é orquestrado de forma desacoplada entre agentes especializados:

```mermaid
flowchart TD
    A["Início: Execução dos Testes Playwright"] --> B{"Houve falha na suíte?"}
    B -->|"Não (Todos Green)"| C["✅ Sanidade Confirmada (Nenhuma cura necessária)"]
    B -->|"Sim (Falha Detectada)"| D["Orchestrator inicia Loop de Self-Healing"]

    subgraph SMA ["Sistema Multiagentes Autônomo"]
        D --> E["🔍 1. AnalystAgent<br/>Triagem de logs, stack trace e identificação do Page Object"]
        E --> F["🛠️ 2. HealerAgent<br/>Geração do patch com seletores semânticos via LLM"]
        F --> G["🛡️ 3. VerifierAgent<br/>Auditoria estática e reexecução empírica do teste"]
        
        G -->|"Rejeitado ou Teste ainda Falha"| H{"Tentativas < Limite?"}
        H -->|"Sim"| E
        H -->|"Não"| I["❌ Falha não solucionada após tentativas"]
    end

    G -->|"Aprovado (Teste Passou)"| J["📦 GitManager<br/>Cria branch dedicada e abre Pull Request no GitHub"]
    J --> K["🎉 PR pronto para revisão humana"]
```

---

## 🔑 2. Pré-requisitos e Provedores de IA

O framework é **agnóstico de fornecedor de IA**. Para que os agentes raciocinem e gerem os patches em linguagem natural, configure no terminal a credencial do provedor de sua preferência:

### Opção A: Google Gemini (Padrão)
```powershell
$env:LLM_PROVIDER="gemini"
$env:GEMINI_API_KEY="sua_chave_gemini_aqui"
# Modelo opcional (padrão: gemini-1.5-pro, compatível com gemini-2.0-flash)
$env:SELF_HEALING_MODEL="gemini-1.5-pro"
```

### Opção B: OpenAI (GPT-4o)
```powershell
$env:LLM_PROVIDER="openai"
$env:OPENAI_API_KEY="sk-..."
$env:SELF_HEALING_MODEL="gpt-4o"
```

### Opção C: GitHub Copilot / GitHub Models
```powershell
$env:LLM_PROVIDER="copilot"
$env:GITHUB_TOKEN="ghp_seu_token_github"
$env:SELF_HEALING_MODEL="gpt-4o"
```

### Opção D: Anthropic Claude
```powershell
$env:LLM_PROVIDER="claude"
$env:ANTHROPIC_API_KEY="sk-ant-..."
$env:SELF_HEALING_MODEL="claude-3-5-sonnet-20241022"
```

---

## 🟢 3. Experimento 1: Teste de Sanidade (Happy Path)

Valida a integração operacional entre o motor em Python e a suíte Playwright sem induzir falhas.

```powershell
# 1. Navegue para o diretório do framework
cd C:\Users\guilh\OneDrive\Documentos\TCC\finance-self-healing-framework

# 2. Execute filtrando por uma especificação
python cli.py --test auth.spec.ts
```

### Comportamento Esperado no Terminal:
```text
==================================================
🚀 [Orchestrator] Iniciando Execução da Suíte de Testes E2E
🤖 [LLM Provider] gemini | Modelo: gemini-1.5-pro (Configurado: True)
==================================================

Running 5 tests using 1 worker
  ✓ 5 passed (17.6s)

✅ [Orchestrator] Todos os testes passaram! Nenhuma autocura necessária.
```

---

## 🔴 4. Experimento 2: Simulação de Falha e Autocura Completa (Mutation Testing)

Este experimento demonstra empiricamente a capacidade do SMA de detectar uma quebra de seletor (*test flakiness*), sintetizar código resiliente e restabelecer o status verde sem intervenção humana.

### Passo 1: Induzir a quebra controlada no seletor
Abra o arquivo [`pages/SettingsPage.ts`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-app-test-automation/pages/SettingsPage.ts#L17) na automação e altere o seletor do botão de alternância do Modo Escuro para um identificador que não existe:

```typescript
// ❌ CÓDIGO ALTERADO PARA INDUZIR A QUEBRA (linha ~17):
this.darkModeToggle = page.locator('#btn-theme-dark-deprecated-broken');
```

### Passo 2: Executar o orquestrador
Execute o CLI passando o teste correspondente:

```powershell
cd C:\Users\guilh\OneDrive\Documentos\TCC\finance-self-healing-framework
python cli.py --test settings.spec.ts --provider gemini
```

### Passo 3: Rastreamento do Ciclo de Autocura nos Logs:
Ao executar, você observará os seguintes eventos encadeados:

1. **Detecção:** O Playwright falha com `TimeoutError: locator.click: Timeout 10000ms exceeded` procurando `#btn-theme-dark-deprecated-broken`.
2. **Triagem (`AnalystAgent`):**
   - Inspeciona o arquivo `playwright-report/test-results.json`.
   - Analisa o stack trace e identifica o Page Object alvo: `pages/SettingsPage.ts`.
   - Diagnostica: *Seletor quebrado ou renomeado no botão de alternância de tema*.
3. **Síntese da Cura (`HealerAgent`):**
   - Consulta a LLM com o código atual de `SettingsPage.ts` e a mensagem de erro.
   - Gera um patch substituindo o id arbitrário por um localizador semântico baseado em acessibilidade:
     ```typescript
     // Patch sugerido pela IA:
     this.darkModeToggle = page.getByRole('button', { name: /escuro|dark|modo escuro/i });
     ```
4. **Auditoria e Validação Empírica (`VerifierAgent`):**
   - **Guarda Estática:** Valida que a IA não adicionou métodos proibidos como `page.waitForTimeout()`.
   - **Escrita em Disco:** Grava a versão curada em `pages/SettingsPage.ts`.
   - **Reexecução Empírica:** Executa novamente `npx playwright test tests/settings.spec.ts`.
   - **Resultado:** O teste é executado e **passa com sucesso**.
5. **Automação de Versionamento (`GitManager`):**
   - Cria a branch `self-healing/settings-spec-<timestamp>`.
   - Realiza o commit atômico:
     ```text
     fix(e2e): self-healing aplicado em pages/SettingsPage.ts
     ```
   - Abre automaticamente um **Pull Request** no GitHub com o descritivo técnico da autocura.

---

## 🧹 5. Como Resetar o Ambiente Após a Demonstração

Após o experimento, caso queira retornar o repositório de testes ao estado limpo original da branch `main`:

```powershell
cd C:\Users\guilh\OneDrive\Documentos\TCC\finance-app-test-automation

# Descarta alterações locais nos Page Objects
git checkout -- pages/

# Garante que a branch local está sincronizada com a origin
git status
```

---

## ⚙️ 6. Parâmetros Avançados de Configuração

As seguintes opções podem ser customizadas no arquivo [`config.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/config.py) ou passadas via variáveis de ambiente:

| Parâmetro | Padrão | Descrição |
| :--- | :--- | :--- |
| `MAX_HEALING_ATTEMPTS` | `2` | Número máximo de iterações do loop `Analyst -> Healer -> Verifier` por teste quebrado. |
| `AUTO_CREATE_PR` | `true` | Se `true`, cria branch e abre PR automaticamente após a autocura validada. |
| `SELF_HEALING_MODEL` | `gemini-1.5-pro` | Permite alterar o modelo (ex.: `gemini-2.0-flash`, `gpt-4o-mini`, `claude-3-5-sonnet-20241022`). |
| `AUTOMATION_DIR` | Auto-detect | Caminho absoluto ou relativo para a pasta onde reside o Playwright. |

---

## 🎓 7. Relevância Acadêmica para a Apresentação do TCC

Durante a defesa ou demonstração do TCC, este experimento comprova empiricamente:
- **Resiliência de Testes:** A manutenção de testes deixa de ser manual e reativa, tornando-se autônoma.
- **Segregação de Papéis no SMA:** Cada agente possui escopo delimitado, evitando alucinações e garantindo que código inválido seja rejeitado pelo `VerifierAgent` antes de qualquer commit.
- **Rastreabilidade e Segurança:** O uso de branches e Pull Requests garante que o desenvolvedor mantenha controle (*Human-in-the-Loop*) sobre as curas propostas pela inteligência artificial.
