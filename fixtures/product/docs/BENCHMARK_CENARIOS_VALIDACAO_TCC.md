# 🏆 Benchmark de Validação Empírica dos 3 Cenários (TCC)

**Data de Validação:** 01/11/2026  
**Taxa Global de Assertividade do Oráculo de Testes:** `100.0% (3/3 Cenários Aprovados)`

---

## 📊 Matriz Comparativa de Resultados

| Cenário | Hipótese Testada | Status da Pipeline | Scripts Curados | Bugs Bloqueados | Assertividade do Oráculo |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | **Bug Real na Interface (Falha de Sistema)** | 🔴 **Reprovada (Protegida)** | 0 | 1 | ✅ **100% Correto** |
| **2** | **Melhoria de Interface (Seletor Obsoleto)** | 🟢 **Aprovada** | 1 | 0 | ✅ **100% Correto** |
| **3** | **Funcionalidade com Casos Mistos (Cura + Bug)** | 🔴 **Reprovada (Protegida)** | 1 | 1 | ✅ **100% Correto** |

---

## 🎯 Análise Conclusiva dos Três Cenários

### 1. Cenário 1: Bug Real na Interface (`STRIPS_US-AUT-03` - Logout)
* **Hipótese:** O clique no botão "Sair" ocorre com sucesso, porém a aplicação não expurga o token JWT e falha ao navegar para `/login`. O teste Playwright quebra por timeout em `expect(page).toHaveURL(/login/)`.
* **Comportamento do SMA:** O `AnalystAgent` consulta a base da verdade e constata que a ação de logout ocorreu, mas o predicado de adição formal $\text{Add}(\text{tela\_atual(login)})$ não foi concretizado pela aplicação.
* **Decisão do Orquestrador:** Classificado formalmente como **`SYSTEM_BUG`** com ação **`FAIL_PIPELINE`**. A autocura foi suspensa para não mascarar o defeito de software e o relatório de triagem (*Onde, Como, Por que*) foi emitido.
* **Resultado:** **Pipeline Reprovada (`exit code 1`)**. Nenhuma alteração induzida no teste.

---

### 2. Cenário 2: Melhoria de Funcionalidade / Mutação de DOM (`STRIPS_US-CFG-01` - Modo Escuro)
* **Hipótese:** O componente de alternância de tema escuro foi modernizado pelo time de engenharia para um componente acessível Radix UI (`button[role="switch"]`). O script antigo quebrava procurando pelo seletor CSS arbitrário `#btn-theme-dark`.
* **Comportamento do SMA:** O `AnalystAgent` confronta o DOM atual com a User Story e confirma que a funcionalidade existe e atende à especificação, caracterizando um falso-negativo por seletor obsoleto.
* **Decisão do Orquestrador:** Classificado como **`SCRIPT_DEFECT`** com ação **`HEAL_SCRIPT`**. O `HealerAgent` sintetiza seletor semântico (`getByRole('switch', ...)`), o `VerifierAgent` audita o patch e valida o teste Playwright verde, e o `GitManager` comita as alterações.
* **Resultado:** **Pipeline Aprovada (`exit code 0`)**. Teste restabelecido sem intervenção humana.

---

### 3. Cenário 3: Funcionalidade Parcial com Casos Mistos (`US-TRN-01` e `RN-TRN-02`)
* **Hipótese:** Em uma mesma rodada de integração contínua da suíte `transactions.spec.ts`, ocorrem duas quebras simultâneas:
  - *Subcaso 3.1:* O campo "Descrição" adotou marcação acessível `aria-label` (mutação de DOM).
  - *Subcaso 3.2:* A validação de valor contábil negativo/nulo (`RN-TRN-02`) foi suprimida por engano na UI, permitindo envio sem disparar mensagem de erro.
* **Comportamento do SMA:** 
  - O Subcaso 3.1 é diagnosticado como `SCRIPT_DEFECT` e curado com sucesso na branch.
  - O Subcaso 3.2 é diagnosticado como `SYSTEM_BUG`, bloqueando a autocura para este teste.
* **Decisão do Orquestrador:** A suíte preserva o commit do teste curado etiquetado com `[BLOCKED BY SYSTEM BUG]`, mas **reprova a pipeline como um todo (`exit code 1`)** para impedir o avanço de deploys não conformes.
* **Resultado:** **Pipeline Reprovada (`exit code 1`)**. Curas válidas salvas; regressão de negócio bloqueante alertada.

---

## 💻 Instruções de Reprodução

Para reproduzir empiricamente os cenários em qualquer máquina:

```powershell
# Executar Cenário 1 isolado (Bug Real)
python finance-self-healing-framework/scenarios/runner.py --scenario 1

# Executar Cenário 2 isolado (Melhoria de UI)
python finance-self-healing-framework/scenarios/runner.py --scenario 2

# Executar Cenário 3 isolado (Cenário Misto)
python finance-self-healing-framework/scenarios/runner.py --scenario 3

# Executar a bateria completa com geração de relatório
python finance-self-healing-framework/scenarios/runner.py --scenario all

# Executar a suíte de asserções unitárias
python -m unittest discover -s finance-self-healing-framework/tests
```
