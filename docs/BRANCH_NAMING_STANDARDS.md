# Diretrizes e Padrão Oficial de Nomenclatura de Branches (Branch-Naming Standards)

Este documento define o padrão oficial de nomenclatura de branches para todo o ecossistema da solução de **Self-Healing Multiagente com LLMs e Ground Truth Formal**, garantindo rastreabilidade, previsibilidade e governança no ciclo de integração contínua (CI/CD).

---

## 1. Estrutura do Padrão Oficial

Todas as branches criadas automaticamente pelo framework de autocura devem obrigatoriamente seguir a seguinte estrutura semântica:

```text
fix/self-healing/<modulo-ou-escopo>-<identificador>
```

### 1.1 Componentes da Nomenclatura

| Componente | Obrigatoriedade | Descrição | Exemplos |
| :--- | :---: | :--- | :--- |
| `fix/self-healing/` | **Sim** | Prefixo padronizado indicando correções automatizadas do SMA | `fix/self-healing/` |
| `<modulo-ou-escopo>` | **Sim** | Slug curto do módulo funcional ou suíte de testes afetada | `crd` (cartões), `trn` (transações), `dsh` (dashboard), `cfg` (configurações), `usr` (usuários), `e2e` (geral) |
| `<identificador>` | **Sim** | Identificador rastreável da execução (`run-<id>` em CI ou `YYYYMMDD-HHMM` local) | `run-42433832120`, `20261108-0145` |

---

## 2. Exemplos Canônicos

### Em Ambiente de Integração Contínua (GitHub Actions)
Quando a execução ocorre no GitHub Actions (`GITHUB_RUN_ID` disponível):
- `fix/self-healing/crd-run-42433832120`
- `fix/self-healing/trn-run-42434500120`
- `fix/self-healing/e2e-run-42435678900`

### Em Ambiente Local ou de Desenvolvimento
Quando a execução é disparada manualmente em ambiente local:
- `fix/self-healing/crd-20261108-0145`
- `fix/self-healing/dsh-20261108-0210`

---

## 3. Diretrizes de Ciclo de Vida da Branch no Self-Healing

1. **Sessão Unificada (Uma Branch por Execução):**
   - O `Orchestrator` inicializa a branch da sessão no início do ciclo de autocura.
   - **Proibido** criar múltiplas branches individuais por teste dentro da mesma rodada de execução. Todas as correções da suíte sob teste são consolidadas e comitadas sequencialmente na mesma branch.
2. **Staging Cirúrgico Obrigatório:**
   - Commits automáticos devem adicionar **apenas** os arquivos estritamente modificados (`pages/*.ts` ou `tests/*.spec.ts`).
   - O uso de `git add .` é expressamente proibido para evitar commits acidentais de `node_modules`, relatórios Playwright ou traces de execução.
3. **Abertura de Pull Request contra a Branch Base Correta:**
   - A branch base para o PR deve ser a branch ativa em execução (ex: `feat/testes-cartao-de-credito` ou `main`), obtida dinamicamente antes do checkout da branch de cura (`gh pr create --base <base_branch> --head <healing_branch>`).
4. **Mensagens de Commit Semânticas:**
   - Formato padronizado: `fix(e2e): [self-healing] correção validada para '<titulo_do_teste>'`.
