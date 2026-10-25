# 🤖 Finance Self-Healing Framework

> **Sistema Multiagente Autônomo para Autocura de Testes End-to-End (E2E)**  
> Parte integrante do Trabalho de Conclusão de Curso (TCC) em Engenharia de Software / Ciência da Computação.

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/tested%20with-Playwright-45ba4b.svg)](https://playwright.dev/)
[![LLM Agnostic](https://img.shields.io/badge/LLM-Gemini%20%7C%20OpenAI%20%7C%20Claude%20%7C%20Copilot-orange.svg)](https://github.com/)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF.svg)](https://github.com/features/actions)

---

## 📌 Visão Geral

Testes de ponta a ponta (E2E) são essenciais para garantir a qualidade de aplicações web modernas, mas frequentemente sofrem com **fragilidade (test flakiness)** causada por mudanças no DOM, renomeação de seletores CSS/XPath, ajustes de layout e atualizações de design system.

O **`finance-self-healing-framework`** é um motor autônomo baseado em **Sistemas Multiagentes (SMA)** e **Modelos de Linguagem de Grande Porte (LLMs)** projetado para:
1. Detectar automaticamente falhas na execução de testes Playwright.
2. Diagnosticar a causa raiz da quebra (seletores obsoletos, timeouts, atributos alterados).
3. Gerar patches de código resilientes aplicando as melhores práticas de automação (*Page Object Model*, localizadores semânticos `getByRole`, ausência de esperas fixas).
4. Validar empiricamente a correção através da reexecução do teste.
5. Criar branch isolada e abrir um **Pull Request** no GitHub com o relatório completo da autocura.

---

## 🏛️ Arquitetura do Sistema Multiagentes (SMA)

O framework adota o padrão de colaboração multiagente com segregação clara de responsabilidades:

```mermaid
flowchart TD
    A[Execução Playwright via PlaywrightTestRunner] --> B{Houve falha?}
    B -- Não --> C[✅ Testes Aprovados com Sucesso]
    B -- Sim --> D[Orchestrator aciona Loop de Self-Healing]
    
    subgraph SMA ["Sistema Multiagentes (SMA)"]
        D --> E["🔍 AnalystAgent (Diagnóstico de Causa Raiz)"]
        E --> F["🛠️ HealerAgent (Geração de Patch Resiliente)"]
        F --> G["🛡️ VerifierAgent (Revisão Estática & Validação Empírica)"]
        G -- Falha ou Rejeição --> H{Tentativas < Max?}
        H -- Sim --> E
        H -- Não --> I[❌ Falha não solucionada após tentativas]
    end
    
    G -- Sucesso --> J["📦 GitManager (Branch + Commit + Pull Request)"]
    J --> K[🎉 Pull Request Aberto para Revisão Humana]
```

---

## 👥 Agentes Especializados

| Agente | Arquivo | Responsabilidade | Tecnologias / Técnicas |
| :--- | :--- | :--- | :--- |
| **Orchestrator** | [`orchestrator.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/orchestrator.py) | Orquestra o ciclo de vida dos testes, gerencia tentativas de autocura e aciona a persistência Git. | Coordenação de pipeline, loops com limite de tentativas. |
| **AnalystAgent** | [`agents/analyst_agent.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/agents/analyst_agent.py) | Faz a triagem do erro Playwright, analisa o stack trace e identifica o Page-Object e o locator quebrado. | Parsing de JSON report, inspeção de stack trace e AST/DOM. |
| **HealerAgent** | [`agents/healer_agent.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/agents/healer_agent.py) | Refatora o código do Page Object implementando seletores resilientes e orientados ao usuário (`getByRole`, `getByLabel`). | Prompt engineering com foco em locators semânticos e boas práticas. |
| **VerifierAgent** | [`agents/verifier_agent.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/agents/verifier_agent.py) | Valida regras estáticas (proibição de `waitForTimeout`), aplica a alteração em disco e reexecuta o teste. | Validação empírica de teste (*test-driven validation*), rollback automático em caso de falha. |

---

## 🛠️ Ferramentas e Utilitários (`tools/`)

- **`PlaywrightTestRunner` ([`tools/test_runner.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/tools/test_runner.py)):**
  - Executa suítes e especificações Playwright (`npx playwright test`).
  - Extrai telemetria estruturada (`TestFailure`), incluindo mensagem de erro, stack trace, trecho de código, screenshots e traces do relatório `test-results.json`.
- **`GitManager` ([`tools/git_manager.py`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/finance-self-healing-framework/tools/git_manager.py)):**
  - Cria branch dedicada para autocura: `self-healing/<nome-do-teste>-<timestamp>`.
  - Realiza commit atômico seguindo convenção SemVer / Conventional Commits (`fix(e2e): self-healing aplicado...`).
  - Efetua push e abre Pull Request no GitHub utilizando o GitHub CLI (`gh`).

---

## 📁 Estrutura de Diretórios

```text
finance-self-healing-framework/
├── agents/                   # Agentes inteligentes especializados do SMA
│   ├── __init__.py
│   ├── base_agent.py         # Classe base abstrata desacoplada de fornecedor de IA
│   ├── analyst_agent.py      # Diagnóstico de causa raiz e identificação do Page Object
│   ├── healer_agent.py       # Geração de código resiliente e refatoração do Page Object
│   └── verifier_agent.py     # Revisão de qualidade estática e reexecução empírica
├── providers/                # Camada Agnóstica de Provedores de IA (Design Factory)
│   ├── __init__.py
│   ├── base_provider.py      # Interface abstrata BaseLLMProvider
│   ├── factory.py            # Fábrica LLMProviderFactory com auto-detecção
│   ├── gemini_provider.py    # Suporte ao Google Gemini (google-genai / SDK legado)
│   ├── openai_provider.py    # Suporte à OpenAI (GPT-4o, o1, o3-mini)
│   ├── claude_provider.py    # Suporte ao Anthropic Claude (Claude 3.5/3.7 Sonnet)
│   ├── copilot_provider.py   # Suporte ao GitHub Copilot / GitHub Models
│   └── custom_provider.py    # Provedores locais ou customizados (Ollama, vLLM, etc.)
├── tools/                    # Ferramentas operacionais de integração
│   ├── __init__.py
│   ├── test_runner.py        # Executor e extrator de telemetria de testes Playwright
│   └── git_manager.py        # Automação de versionamento, commits e abertura de PR
├── cli.py                    # Ponto de entrada CLI (suporta --provider e --model)
├── config.py                 # Parâmetros de ambiente, caminhos e limites de tentativas
├── orchestrator.py           # Orquestrador central do fluxo de autocura
├── requirements.txt          # Dependências Python do framework
└── README.md                 # Documentação do framework
```

---

## 🚀 Como Começar

### 1. Pré-requisitos
- **Python 3.10 ou superior**
- **Node.js 18+** com o projeto de testes Playwright configurado (geralmente na pasta irmã `finance-app-test-automation` ou `automation`).
- **Chave de API de LLM** (Google Gemini ou OpenAI).

### 2. Instalação das Dependências Python

Recomenda-se criar um ambiente virtual:

```bash
# Criar ambiente virtual
python -m venv .venv

# Ativar no Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Ativar no Linux/macOS
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configuração de Variáveis de Ambiente

O framework é **agnóstico de fornecedor de IA**. Configure as credenciais do provedor que deseja utilizar:

#### Opção A: Google Gemini
```bash
export LLM_PROVIDER="gemini"
export GEMINI_API_KEY="sua_chave_gemini_aqui"
# Modelo opcional (padrão: gemini-1.5-pro, suporte a gemini-2.0-flash, gemini-2.5-pro)
export SELF_HEALING_MODEL="gemini-1.5-pro"
```

#### Opção B: OpenAI
```bash
export LLM_PROVIDER="openai"
export OPENAI_API_KEY="sua_chave_openai_aqui"
# Modelo opcional (padrão: gpt-4o, suporte a gpt-4o-mini, o1, o3-mini)
export SELF_HEALING_MODEL="gpt-4o"
```

#### Opção C: Anthropic Claude
```bash
export LLM_PROVIDER="claude"
export ANTHROPIC_API_KEY="sua_chave_anthropic_aqui"
# Modelo opcional (padrão: claude-3-5-sonnet-20241022, suporte a claude-3-7-sonnet)
export SELF_HEALING_MODEL="claude-3-5-sonnet-20241022"
```

#### Opção D: GitHub Copilot / GitHub Models
```bash
export LLM_PROVIDER="copilot"
# Utiliza o Personal Access Token do GitHub
export GITHUB_TOKEN="ghp_seu_token_github"
# Modelo opcional (padrão: gpt-4o, suporte a Claude-3.5-Sonnet, Meta-Llama-3.1, etc.)
export SELF_HEALING_MODEL="gpt-4o"
```

#### Opção E: Modelos Locais / Custom (Ollama, vLLM, LM Studio)
```bash
export LLM_PROVIDER="custom"
export CUSTOM_LLM_BASE_URL="http://localhost:11434/v1"
export SELF_HEALING_MODEL="qwen2.5-coder"
```

#### Outros Parâmetros Gerais
```bash
# Número máximo de tentativas de autocura por falha (padrão: 2)
export MAX_HEALING_ATTEMPTS="2"

# Criar Pull Request automaticamente quando o teste for curado
export AUTO_CREATE_PR="true"

# Caminho para o repositório de automação (opcional se estiver no diretório padrão)
# export AUTOMATION_DIR="../finance-app-test-automation"
```

---

## 💻 Modos de Uso

### Execução via CLI com Provedor Definido
Você pode alternar o modelo e provedor diretamente via linha de comando sem precisar mexer em variáveis de ambiente:

```bash
# Executar com Gemini
python cli.py --provider gemini --model gemini-1.5-pro

# Executar com OpenAI (GPT-4o)
python cli.py --provider openai --model gpt-4o

# Executar com Anthropic Claude
python cli.py --provider claude --model claude-3-5-sonnet-20241022

# Executar com GitHub Copilot (GitHub Models)
python cli.py --provider copilot --model gpt-4o

# Filtrando teste específico
python cli.py --provider claude --test auth.spec.ts
```

```bash
python cli.py --test auth.spec.ts
```

### Execução como Módulo Python
```bash
python -m cli --test transactions.spec.ts
```

---

## 🔄 O Ciclo de Autocura na Prática

1. **Quebra do Teste:** Um seletor como `page.locator('#btn-submit-login')` falha porque o frontend alterou o id para `#submit-auth-btn`.
2. **Triagem (`AnalystAgent`):** Inspeciona o `test-results.json`, localiza `LoginPage.ts` e identifica que a falha ocorreu na ação de submissão do formulário.
3. **Cura (`HealerAgent`):** Substitui o ID frágil por uma abordagem semântica do Playwright:
   ```typescript
   // ANTES (Frágil):
   await this.page.locator('#btn-submit-login').click();

   // DEPOIS (Resiliente / Healed):
   await this.page.getByRole('button', { name: /entrar|login/i }).click();
   ```
4. **Verificação (`VerifierAgent`):**
   - Garante que nenhuma espera fixa prejudicial (`waitForTimeout`) foi inserida.
   - Escreve o código curado no arquivo `LoginPage.ts`.
   - Reexecuta `npx playwright test auth.spec.ts`.
   - **Resultado:** Teste aprovado com sucesso!
5. **Persistência (`GitManager`):**
   - Cria o branch `self-healing/auth-spec-20261022-220000`.
   - Comita as alterações.
   - Abre um Pull Request documentando a causa raiz e a validação empírica.

---

## 🌐 Integração com a Esteira CI/CD (GitHub Actions)

Este framework foi desenhado para operar como o núcleo da esteira de CI/CD localizada em [`.github/workflows/e2e-self-healing.yml`](file:///C:/Users/guilh/OneDrive/Documentos/TCC/.github/workflows/e2e-self-healing.yml):

```yaml
- name: 🚀 Executar Suíte E2E com Orquestrador de Self-Healing
  env:
    GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
    AUTO_CREATE_PR: 'true'
  run: |
    python -m cli --test "${{ github.event.inputs.test_filter }}"
```

Quando um teste quebra na pipeline, o framework cura o código e submete um PR automaticamente para a branch `main`, permitindo aos desenvolvedores revisarem a autocura antes de realizar o merge.

---

## 🛡️ Políticas de Resiliência e Qualidade

- **Fallback Heurístico:** Caso nenhuma chave de API externa esteja configurada, o framework opera em modo de simulação/diagnóstico sem quebrar a execução.
- **Rollback Imediato:** Se o código gerado pelo `HealerAgent` não compilar ou não fizer o teste passar durante a reexecução do `VerifierAgent`, o arquivo original é restaurado imediatamente.
- **Anti-Pattern Guard:** Rejeição automática de código com timeouts arbitrários (`page.waitForTimeout`), garantindo adesão às boas práticas de esperas assíncronas do Playwright.

---

## 🎓 Contexto Acadêmico (TCC)

Este projeto faz parte da pesquisa de conclusão de curso com o tema:
> **"Autocura de Testes End-to-End em Aplicações Financeiras através de Sistemas Multiagentes e Modelos de Linguagem de Grande Porte"**

### Repositórios e Módulos Relacionados:
- `finance-app-backend`: API RESTful e regras de negócio financeiras.
- `finance-app-frontend`: Interface web do usuário (React/TypeScript).
- `finance-app-test-automation`: Suíte de testes funcionais com Playwright (POM + AAA).
- `finance-self-healing-framework`: **(Este repositório)** Motor multiagente de autocura.
- `terraform`: Infraestrutura como Código para persistência de relatórios no AWS S3 e autenticação OIDC.
