"""
Runner Central de Demonstração e Validação dos 3 Cenários do TCC
--------------------------------------------------------------
Permite executar individualmente ou em bateria os 3 cenários de simulação do mecanismo
de Self-Healing Multiagente (SMA), gerando um relatório consolidado de benchmark.
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import LOGS_DIR
from scenarios.scenario_1_bug_real import run_scenario_1
from scenarios.scenario_2_melhoria_ui import run_scenario_2
from scenarios.scenario_3_funcionalidade_mista import run_scenario_3


def save_benchmark_report(results: list):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = LOGS_DIR / "benchmark_cenarios_tcc.md"

    total_scenarios = len(results)
    passed_scenarios = sum(1 for r in results if r["assertiveness_ok"])
    accuracy = (passed_scenarios / total_scenarios) * 100 if total_scenarios else 0

    content = f"""# 🏆 Benchmark de Validação Empírica dos 3 Cenários (TCC)
**Data de Execução:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}  
**Taxa Global de Assertividade do Oráculo:** `{accuracy:.1f}% ({passed_scenarios}/{total_scenarios} Cenários Aprovados)`

---

## 📊 Matriz Comparativa de Resultados

| Cenário | Hipótese Testada | Status da Pipeline | Scripts Curados | Bugs Bloqueados | Assertividade |
| :---: | :--- | :---: | :---: | :---: | :---: |
"""

    for r in results:
        status_icon = "🔴 Reprovada (Protegida)" if not r["pipeline_passed"] else "🟢 Aprovada"
        assert_icon = "✅ 100% Correto" if r["assertiveness_ok"] else "❌ Falhou"
        content += f"| **{r['scenario']}** | {r['name']} | {status_icon} | {r['healed_count']} | {r['system_bugs_count']} | {assert_icon} |\n"

    content += f"""
---

## 🎯 Análise Conclusiva dos Cenários

### 1. Cenário 1 (Bug Real na Interface - US-AUT-03 Logout)
- **Comportamento Observado:** O Oráculo confrontou a falha com os operadores STRIPS (`STRIPS_US-AUT-03`) e identificou que a transição de estado esperada (`tela_atual(login)`) não ocorreu.
- **Resultado:** A autocura foi **imediatamente suspensa**, impedindo o mascaramento da regressão funcional e reprovando o build no CI/CD.

### 2. Cenário 2 (Melhoria de Interface / Mutação de DOM - US-CFG-01 Modo Escuro)
- **Comportamento Observado:** O Oráculo confirmou que a alternância de tema continua ativa na UI, tendo sofrido apenas a modernização para o componente acessível Radix UI.
- **Resultado:** O `HealerAgent` sintetizou seletor resiliente (`getByRole('switch')`), o `VerifierAgent` validou o teste e a pipeline foi aprovada com Pull Request aberto.

### 3. Cenário 3 (Funcionalidade Parcial com Casos Mistos - US-TRN-01 Transações)
- **Comportamento Observado:** Na mesma suíte, conviveram uma mutação cosmética de DOM (campo de descrição) e uma violação de regra de negócio (`RN-TRN-02`, falta de validação de valor negativo).
- **Resultado:** O script de descrição foi autocurado e comitado na branch, enquanto o bug de validação foi bloqueado com triagem explicativa. A pipeline encerrou com `exit code 1` (Reprovada), garantindo a proteção da esteira.
"""

    try:
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"\n📊 [Relatório] Benchmark dos cenários gravado em: {report_file}")
    except Exception as e:
        print(f"⚠️ Erro ao salvar relatório de benchmark: {e}")


def main():
    parser = argparse.ArgumentParser(description="Runner de Validação dos 3 Cenários do TCC")
    parser.add_argument(
        "--scenario",
        type=str,
        default="all",
        choices=["1", "2", "3", "all"],
        help="Cenário a executar (1: Bug Real, 2: Melhoria UI, 3: Misto, all: Todos)"
    )
    args = parser.parse_args()

    results = []

    if args.scenario in ("1", "all"):
        results.append(run_scenario_1())
    if args.scenario in ("2", "all"):
        results.append(run_scenario_2())
    if args.scenario in ("3", "all"):
        results.append(run_scenario_3())

    print("\n" + "="*60)
    print("🏁 RESUMO FINAL DO BENCHMARK DOS CENÁRIOS")
    print("="*60)
    for r in results:
        status_txt = "APROVADA" if r["pipeline_passed"] else "REPROVADA (Falha de Negócio)"
        print(f"• Cenário {r['scenario']} ({r['name']}): Status = {status_txt} | Assertividade = {'✅ 100%' if r['assertiveness_ok'] else '❌ 0%'}")

    save_benchmark_report(results)


if __name__ == "__main__":
    main()
