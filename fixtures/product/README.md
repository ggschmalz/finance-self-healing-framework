# 📦 Finance App - Base da Verdade & Especificação de Produto

Este repositório centraliza a **Base da Verdade (Ground Truth & Test Oracle)** do ecossistema **Finance App**. Ele foi estruturado para ser consumido de forma rápida, determinística e com alta eficiência de tokens pelo **`AnalystAgent`** do framework multiagente de Self-Healing.

---

## 🏛️ Arquitetura do Repositório

```text
finance-app-product/
├── traceability_matrix.json                # 🎯 Matriz central de mapeamento O(1) para o AnalystAgent
├── system-under-test/                      # 🏗️ Arquitetura, componentes e contratos da aplicação
│   └── architecture_and_contracts.md      # Especificação completa do SUT (Frontend + Backend)
├── requirements/                           # 📜 Regras de negócio e requisitos funcionais
│   └── master_requirements.md             # Documento Mestre de Requisitos (RF e RN)
├── specifications/                         # 📂 Especificações modulares por domínio (US + STRIPS)
│   ├── auth/                              # Módulo 1: Autenticação Federada Google & JWT
│   │   ├── US-AUT-01_*.md ... US-AUT-03_*.md
│   │   └── STRIPS_US-AUT-01_*.md ... STRIPS_US-AUT-03_*.md
│   ├── transactions/                      # Módulo 2: Gestão de Lançamentos Financeiros
│   │   ├── US-TRN-01_*.md ... US-TRN-06_*.md
│   │   └── STRIPS_US-TRN-01_*.md ... STRIPS_US-TRN-06_*.md
│   ├── dashboard/                         # Módulo 3: Métricas, Gráficos e Câmbio
│   │   ├── US-DSH-01_*.md ... US-DSH-03_*.md
│   │   └── STRIPS_US-DSH-01_*.md ... STRIPS_US-DSH-03_*.md
│   ├── settings/                          # Módulo 4: Tema de Aparência e Idioma/Moeda
│   │   ├── US-CFG-01_*.md, US-CFG-02_*.md
│   │   └── STRIPS_US-CFG-01_*.md, STRIPS_US-CFG-02_*.md
│   └── users/                             # Módulo 5: Gestão Administrativa RBAC
│       ├── US-USR-01_*.md ... US-USR-03_*.md
│       └── STRIPS_US-USR-01_*.md ... STRIPS_US-USR-03_*.md
├── planner/                                # 🧠 Formalização lógica para o Planejador STRIPS
│   ├── formalizacao_strips_consolidada.md # Tabela e regras consolidadas
│   └── operadores_planejador.pl           # Operadores em sintaxe Prolog
└── docs/                                   # 📚 Documentações técnicas e guias do orquestrador
    ├── MECANISMO_SELF_HEALING_ESTRUTURACAO_TESTES_IMPLEMENTACAO.md
    └── SELF_HEALING_TESTING_GUIDE.md
```

---

## 🤖 Como o `AnalystAgent` Consome Esta Base

O `AnalystAgent` utiliza esta base para resolver o **Problema do Oráculo de Teste**, diferenciando seletor quebrado (*script defect*) de falha na aplicação (*system bug*):

1. **Leitura da Falha do Teste:** O agente recebe o arquivo que falhou no Playwright (ex: `tests/transactions.spec.ts`).
2. **Lookup na Matriz (`traceability_matrix.json`):**
   ```python
   # Exemplo de consumo no AnalystAgent:
   mapping = matrix["test_mappings"]["transactions.spec.ts"]
   user_stories = mapping["user_stories"]
   strips_rules = mapping["strips_operators"]
   ```
3. **Cruzamento de Estados:**
   - **História de Usuário (US):** Fornece critérios de aceite BDD (*Given-When-Then*) e atributos esperados no DOM (`data-testid`).
   - **Operador STRIPS:** Fornece as pré-condições $\text{Pre}(a)$ e pós-condições $\text{Add}(a)$ e $\text{Del}(a)$.
4. **Veredito:**
   - Se a pós-condição $\text{Add}(a)$ ocorreu no sistema, mas o locator do teste está obsoleto $\rightarrow$ **`SCRIPT_DEFECT`** (Dispara `HealerAgent`).
   - Se a ação foi executada e a pós-condição $\text{Add}(a)$ não se concretizou $\rightarrow$ **`SYSTEM_BUG`** (Falha a pipeline com relatório explicativo).

---

## 📁 Materiais de Apoio e Rascunhos

Arquivos de pesquisa teórica, papers em PDF, guias DevOps e rascunhos acadêmicos foram preservados fora do repositório de produto na pasta:
`C:\Users\guilh\OneDrive\Documentos\TCC\TEMP/`
