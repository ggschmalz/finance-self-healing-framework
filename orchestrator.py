import os
import sys
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    MAX_HEALING_ATTEMPTS,
    MIN_HEALING_CONFIDENCE,
    AUTO_CREATE_PR,
    LOGS_DIR
)
from tools.test_runner import PlaywrightTestRunner, TestFailure
from tools.git_manager import GitManager
from agents.analyst_agent import AnalystAgent
from agents.healer_agent import HealerAgent
from agents.verifier_agent import VerifierAgent
from providers.factory import get_llm_provider, BaseLLMProvider


class SelfHealingOrchestrator:
    """
    Orquestrador Central do Sistema Multiagentes de Self-Healing:
    Gerencia o ciclo de vida da execução de testes, consulta ao Oráculo de Testes
    (AnalystAgent), coordenação do feedback loop iterativo de autocura (Healer + Verifier),
    persistência de logs em disco e geração de relatórios de CI/CD.
    """

    def __init__(self, provider_name: str = None, model: str = None):
        self.provider: BaseLLMProvider = get_llm_provider(provider_name=provider_name, model=model)
        self.test_runner = PlaywrightTestRunner()
        self.git_manager = GitManager()
        self.analyst = AnalystAgent(provider=self.provider)
        self.healer = HealerAgent(provider=self.provider)
        self.verifier = VerifierAgent(test_runner=self.test_runner, provider=self.provider)

        # Telemetria da execução corrente
        self.execution_start_time: float = 0.0
        self.execution_duration_sec: float = 0.0
        self.healed_tests: List[Dict[str, Any]] = []
        self.system_bugs: List[Dict[str, Any]] = []
        self.unresolved_scripts: List[Dict[str, Any]] = []
        self.execution_log: Dict[str, Any] = {}

    def run_pipeline(self, test_filter: str = None) -> bool:
        self.execution_start_time = time.time()
        provider_info = self.provider.get_info()

        print("==================================================")
        print("🚀 [Orchestrator] Iniciando Execução da Suíte de Testes E2E")
        print(f"🤖 [LLM Provider] {provider_info['provider']} | Modelo: {provider_info['model']} (Configurado: {provider_info['configured']})")
        print("==================================================")

        # 1. Execução Inicial dos Testes Playwright
        initial_result = self.test_runner.run_tests(test_filter=test_filter)

        if initial_result.passed:
            print(f"\n✅ [Orchestrator] Todos os {initial_result.total_tests} testes passaram! Nenhuma intervenção necessária.")
            self.execution_duration_sec = time.time() - self.execution_start_time
            self._save_execution_logs(passed=True, total_tests=initial_result.total_tests, failures=[])
            self._write_github_step_summary(passed=True, failures=[], total_tests=initial_result.total_tests)
            return True

        print(f"\n⚠️ [Orchestrator] {len(initial_result.failures)} teste(s) falharam.")
        print("🔍 Iniciando triagem formal com o Oráculo de Teste (AnalystAgent)...")

        all_healed = True

        for idx, failure in enumerate(initial_result.failures, 1):
            print(f"\n--------------------------------------------------")
            print(f"📋 [Orchestrator] Analisando Falha #{idx}: {failure.title}")
            print(f"--------------------------------------------------")

            success = self._process_failure(failure)
            if not success:
                all_healed = False

        self.execution_duration_sec = time.time() - self.execution_start_time

        # Determinação do status final da pipeline:
        # Se houver qualquer BUG REAL DE SISTEMA, a pipeline DEVE falhar (Opção A)
        has_system_bugs = len(self.system_bugs) > 0
        pipeline_passed = all_healed and not has_system_bugs

        self._print_execution_summary(pipeline_passed)
        self._save_execution_logs(passed=pipeline_passed, total_tests=initial_result.total_tests, failures=initial_result.failures)
        self._write_github_step_summary(passed=pipeline_passed, failures=initial_result.failures, total_tests=initial_result.total_tests)

        return pipeline_passed

    def _process_failure(self, failure: TestFailure) -> bool:
        # Passo 1: Triagem e Diagnóstico com o Oráculo da Base da Verdade
        print(f"🤖 [1/3] Acionando {self.analyst.name} para classificação formal...")
        analysis_result = self.analyst.run({"failure": failure})

        if analysis_result.get("status") != "success":
            print(f"❌ Falha no diagnóstico: {analysis_result.get('message')}")
            self.unresolved_scripts.append({
                "test_title": failure.title,
                "reason": f"Falha no diagnóstico do analista: {analysis_result.get('message')}"
            })
            return False

        failure_type = analysis_result.get("failure_type", "SYSTEM_BUG")
        action_required = analysis_result.get("action_required", "FAIL_PIPELINE")
        confidence = analysis_result.get("confidence_score", 0.0)
        triage = analysis_result.get("triage_report", {})
        spec_ref = analysis_result.get("specification_reference", "N/A")

        print(f"\n📊 [Veredito do Oráculo]: {failure_type} (Confiança: {confidence:.2f})")
        print(f"🎯 [Ação Requerida]: {action_required} | Especificação: {spec_ref}")

        # Se for BUG REAL DO SISTEMA, NUNCA AUTOCURAR O TESTE!
        if action_required == "FAIL_PIPELINE" or failure_type == "SYSTEM_BUG":
            print("\n🛑 [Oráculo de Teste] REGRESSÃO / BUG REAL DE SISTEMA IDENTIFICADO!")
            print(f"📌 [Onde]: {triage.get('where', 'N/A')}")
            print(f"⚙️ [Como]: {triage.get('how', failure.error_message[:150])}")
            print(f"💡 [Por que]: {triage.get('why', 'Violação de regras de produto')}")
            print("⛔ Autocura NÃO permitida para não mascarar defeitos da aplicação sob teste.")

            self.system_bugs.append({
                "test_title": failure.title,
                "file_path": failure.file_path,
                "spec_ref": spec_ref,
                "confidence": confidence,
                "triage": triage,
                "analysis": analysis_result
            })
            return False

        # Guarda de Confiança: não curar caso a confiança esteja abaixo do limiar
        if confidence < MIN_HEALING_CONFIDENCE:
            print(f"⚠️ Confiança de autocura ({confidence:.2f}) abaixo do limiar mínimo ({MIN_HEALING_CONFIDENCE:.2f}).")
            print("⛔ Autocura suspensa por segurança para revisão manual.")
            self.unresolved_scripts.append({
                "test_title": failure.title,
                "reason": f"Confiança insuficiente ({confidence:.2f} < {MIN_HEALING_CONFIDENCE:.2f})"
            })
            return False

        # Se for SCRIPT_DEFECT, aciona o ciclo de autocura com feedback loop iterativo
        return self._execute_healing_loop(failure, analysis_result)

    def _execute_healing_loop(self, failure: TestFailure, analysis_result: Dict[str, Any]) -> bool:
        target_file = analysis_result.get("target_file")
        print(f"🔧 Iniciando ciclo autônomo de cura para: {target_file}")

        verifier_feedback = None
        attempt_history = []

        for attempt in range(1, MAX_HEALING_ATTEMPTS + 1):
            print(f"\n🔁 Tentativa de Autocura {attempt}/{MAX_HEALING_ATTEMPTS}")

            # Monta o contexto para o HealerAgent com Feedback Loop da tentativa anterior
            context_for_healer = dict(analysis_result)
            context_for_healer["attempt_number"] = attempt
            if verifier_feedback:
                print(f"🔄 [Feedback Loop] Injetando retorno da tentativa anterior no HealerAgent...")
                context_for_healer["previous_attempt_error"] = verifier_feedback

            # Passo 2: Geração da Correção
            print(f"🤖 [2/3] Acionando {self.healer.name}...")
            healer_result = self.healer.run(context_for_healer)

            if healer_result.get("status") != "success":
                msg = healer_result.get("message", "Erro desconhecido na geração do patch")
                print(f"❌ Falha na geração da cura: {msg}")
                verifier_feedback = f"Healer falhou na geração do patch: {msg}"
                attempt_history.append({"attempt": attempt, "status": "healer_error", "details": msg})
                continue

            # Passo 3: Verificação Empírica e Guardrails Estáticos
            print(f"🤖 [3/3] Acionando {self.verifier.name}...")
            verifier_context = {
                **healer_result,
                "test_title": failure.title,
                "test_file_path": failure.file_path
            }
            verification_result = self.verifier.run(verifier_context)

            if verification_result.get("verified"):
                print(f"✨ [Sucesso] Falha de script curada e validada na tentativa {attempt}!")

                healed_entry = {
                    "test_title": failure.title,
                    "target_file": target_file,
                    "attempt": attempt,
                    "spec_ref": analysis_result.get("specification_reference", "N/A"),
                    "patch_summary": analysis_result.get("healing_recommendations", "Ajuste de seletores"),
                    "history": attempt_history
                }
                self.healed_tests.append(healed_entry)

                # Persistência via Git e PR
                if AUTO_CREATE_PR:
                    has_blockers = len(self.system_bugs) > 0
                    self._persist_fix(
                        failure.title,
                        analysis_result.get("analysis", ""),
                        target_file=target_file,
                        is_blocked=has_blockers
                    )

                return True
            else:
                verifier_feedback = verification_result.get("message") or verification_result.get("error", "Teste continuou falhando")
                print(f"⚠️ [Tentativa {attempt}] Verificação rejeitou o patch: {verifier_feedback}")
                attempt_history.append({"attempt": attempt, "status": "verifier_rejected", "details": verifier_feedback})

        self.unresolved_scripts.append({
            "test_title": failure.title,
            "target_file": target_file,
            "reason": f"Esgotadas {MAX_HEALING_ATTEMPTS} tentativas sem validação com sucesso",
            "history": attempt_history
        })
        return False

    def _infer_scope(self, text: str) -> str:
        t = (text or "").lower()
        if "crd" in t or "credit" in t or "cartao" in t or "fatura" in t:
            return "crd"
        elif "trn" in t or "transac" in t:
            return "trn"
        elif "dsh" in t or "dash" in t:
            return "dsh"
        elif "cfg" in t or "setting" in t or "config" in t:
            return "cfg"
        elif "usr" in t or "user" in t or "usuario" in t:
            return "usr"
        elif "aut" in t or "auth" in t or "login" in t:
            return "aut"
        elif "hom" in t or "home" in t or "menu" in t:
            return "hom"
        return "e2e"

    def _persist_fix(
        self,
        test_title: str,
        diagnostic: str,
        target_file: Optional[str] = None,
        is_blocked: bool = False
    ):
        print("\n📦 [Git Manager] Persistindo correção no repositório...")
        scope = self._infer_scope(test_title)
        branch = self.git_manager.ensure_session_branch(scope=scope)

        tag = "[BLOCKED BY SYSTEM BUG]" if is_blocked else ""
        commit_msg = f"fix(e2e): {tag} self-healing aplicado para '{test_title}'".strip()
        
        if target_file:
            committed = self.git_manager.commit_file(target_file, commit_msg)
        else:
            committed = self.git_manager.commit_changes(commit_msg)

        if committed:
            status_warning = ""
            if is_blocked:
                status_warning = (
                    "> [!WARNING]\n"
                    "> **Atenção:** Esta suíte de testes também detectou regressões/bugs funcionais de produto na mesma rodada.\n"
                    "> O script foi curado com sucesso, mas a aprovação do deploy permanece bloqueada até correção da aplicação.\n\n"
                )

            pr_body = (
                "## 🤖 Autocura Aplicada Automaticamente (Self-Healing SMA)\n\n"
                f"{status_warning}"
                f"**Teste Afetado:** `{test_title}`\n\n"
                "### 🔍 Diagnóstico do Oráculo de Testes (AnalystAgent)\n"
                f"{diagnostic}\n\n"
                "### ✅ Validação Empírica\n"
                "O VerifierAgent reexecutou a suíte Playwright e confirmou a aprovação do teste sem violação de guardrails."
            )
            pr_title = f"fix(e2e): {tag} self-healing para {test_title}".strip()
            self.git_manager.push_and_create_pr(
                branch=branch,
                title=pr_title,
                body=pr_body
            )

    def _print_execution_summary(self, all_success: bool):
        print("\n==================================================")
        print("📊 [Orchestrator] RESUMO FINAL DA EXECUÇÃO")
        print("==================================================")
        print(f"⏱️ Duração Total: {self.execution_duration_sec:.2f}s")
        print(f"🟢 Testes Autocurados com Sucesso: {len(self.healed_tests)}")
        for item in self.healed_tests:
            print(f"   • {item['test_title']} ({item['target_file']}) [Tentativa {item['attempt']}]")

        print(f"🔴 Bugs Reais de Produto Identificados: {len(self.system_bugs)}")
        for item in self.system_bugs:
            print(f"   • {item['test_title']} [{item['spec_ref']}]")

        print(f"⚠️ Scripts Não Resolvidos: {len(self.unresolved_scripts)}")
        for item in self.unresolved_scripts:
            print(f"   • {item['test_title']} ({item['reason']})")

        print("--------------------------------------------------")
        if all_success:
            print("🎉 [Status]: PIPELINE APROVADA (Todas as quebras de automação foram curadas com sucesso)")
        else:
            print("❌ [Status]: PIPELINE REPROVADA (Existem bugs de produto ou falhas não curadas)")
        print("==================================================")

    def _save_execution_logs(self, passed: bool, total_tests: int, failures: List[TestFailure]):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.execution_log = {
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": round(self.execution_duration_sec, 2),
            "status": "PASSED" if passed else "FAILED",
            "provider": self.provider.get_info(),
            "summary": {
                "total_tests_executed": total_tests,
                "total_failures_detected": len(failures),
                "healed_count": len(self.healed_tests),
                "system_bugs_count": len(self.system_bugs),
                "unresolved_count": len(self.unresolved_scripts)
            },
            "healed_tests": self.healed_tests,
            "system_bugs": self.system_bugs,
            "unresolved_scripts": self.unresolved_scripts
        }

        try:
            # 1. Salvar JSON mais recente e histórico
            latest_json = LOGS_DIR / "execution_latest.json"
            history_json = LOGS_DIR / f"run_{timestamp}.json"

            with open(latest_json, "w", encoding="utf-8") as f:
                json.dump(self.execution_log, f, indent=2, ensure_ascii=False)

            with open(history_json, "w", encoding="utf-8") as f:
                json.dump(self.execution_log, f, indent=2, ensure_ascii=False)

            # 2. Salvar Markdown legível
            latest_md = LOGS_DIR / "execution_latest.md"
            with open(latest_md, "w", encoding="utf-8") as f:
                f.write(f"# 🛡️ Relatório de Execução - Self-Healing SMA ({timestamp})\n\n")
                f.write(f"- **Status Geral:** `{'APROVADO' if passed else 'REPROVADO'}`\n")
                f.write(f"- **Duração:** `{self.execution_duration_sec:.2f} segundos`\n")
                f.write(f"- **Provedor LLM:** `{self.provider.get_info()['provider']} ({self.provider.get_info()['model']})`\n\n")

                f.write("## 📊 Métricas Consolidadas\n\n")
                f.write(f"| Métrica | Quantidade |\n| :--- | :--- |\n")
                f.write(f"| Falhas Detectadas | {len(failures)} |\n")
                f.write(f"| Scripts Autocurados | {len(self.healed_tests)} |\n")
                f.write(f"| Bugs Reais de Produto (Regressões) | {len(self.system_bugs)} |\n")
                f.write(f"| Falhas Não Resolvidas | {len(self.unresolved_scripts)} |\n\n")

                if self.system_bugs:
                    f.write("## 🛑 Bugs Reais de Produto Detectados (Não Autocuráveis)\n\n")
                    for bug in self.system_bugs:
                        t = bug.get("triage", {})
                        f.write(f"### ❌ `{bug['test_title']}`\n")
                        f.write(f"- **Especificação:** `{bug['spec_ref']}`\n")
                        f.write(f"- **Onde:** {t.get('where', 'N/A')}\n")
                        f.write(f"- **Como:** {t.get('how', 'N/A')}\n")
                        f.write(f"- **Por que:** {t.get('why', 'N/A')}\n\n")

                if self.healed_tests:
                    f.write("## 🟢 Scripts Autocurados\n\n")
                    for healed in self.healed_tests:
                        f.write(f"### ✅ `{healed['test_title']}`\n")
                        f.write(f"- **Arquivo:** `{healed['target_file']}`\n")
                        f.write(f"- **Tentativa com Sucesso:** `{healed['attempt']}`\n")
                        f.write(f"- **Especificação Referenciada:** `{healed['spec_ref']}`\n")
                        f.write(f"- **Ação:** {healed['patch_summary']}\n\n")

                if self.unresolved_scripts:
                    f.write("## ⚠️ Scripts Não Resolvidos / Pendentes de Revisão Humana\n\n")
                    for pending in self.unresolved_scripts:
                        f.write(f"### ⚠️ `{pending['test_title']}`\n")
                        f.write(f"- **Arquivo:** `{pending.get('target_file') or 'N/A'}`\n")
                        f.write(f"- **Motivo:** {pending.get('reason', 'N/A')}\n")
                        if pending.get("history"):
                            last_err = pending["history"][-1].get("details", "")
                            if last_err:
                                f.write(f"- **Último Retorno do Verificador:** {last_err}\n")
                        f.write("\n")

            print(f"📄 [Logs] Relatórios de execução salvos com sucesso em: {LOGS_DIR}")
        except Exception as e:
            print(f"⚠️ [Orchestrator] Falha ao salvar logs em disco: {e}")

    def _write_github_step_summary(self, passed: bool, failures: List[TestFailure], total_tests: int = 0):
        summary_file = os.getenv("GITHUB_STEP_SUMMARY")
        if not summary_file:
            return

        try:
            with open(summary_file, "a", encoding="utf-8") as f:
                f.write("# 🛡️ Relatório do Mecanismo de Self-Healing Multiagente\n\n")
                status_badge = "🟢 APROVADO" if passed else "🔴 REPROVADO"
                f.write(f"### Status da Pipeline: {status_badge}\n\n")
                f.write(f"⏱️ **Duração da Análise e Execução:** `{self.execution_duration_sec:.2f}s` | 🤖 **Provedor:** `{self.provider.get_info()['provider']} ({self.provider.get_info()['model']})`\n\n")

                f.write("| Total Testes | Total Falhas | Scripts Curados | Bugs de Produto | Scripts Pendentes |\n")
                f.write("| :---: | :---: | :---: | :---: | :---: |\n")
                f.write(f"| {total_tests} | {len(failures)} | {len(self.healed_tests)} | {len(self.system_bugs)} | {len(self.unresolved_scripts)} |\n\n")

                if self.system_bugs:
                    f.write("> [!CAUTION]\n")
                    f.write("> **REGRESSÃO DE PRODUTO IDENTIFICADA:** Testes válidos falharam devido a não-conformidade funcional da aplicação. A autocura foi suspensa para preservar o controle de qualidade.\n\n")
                    f.write("### 🛑 Detalhamento de Bugs Reais de Produto\n\n")
                    f.write("| Teste | Especificação | Onde | Diagnóstico do Oráculo |\n")
                    f.write("| :--- | :--- | :--- | :--- |\n")
                    for bug in self.system_bugs:
                        triage = bug.get("triage", {})
                        f.write(f"| `{bug['test_title']}` | `{bug['spec_ref']}` | {triage.get('where', 'N/A')} | **Como:** {triage.get('how', 'N/A')}<br/>**Por que:** {triage.get('why', 'N/A')} |\n")
                    f.write("\n")

                if self.healed_tests:
                    f.write("### 🟢 Scripts Autocurados pelo SMA\n\n")
                    f.write("| Teste | Arquivo Alvo | Tentativas | Correção Aplicada |\n")
                    f.write("| :--- | :--- | :---: | :--- |\n")
                    for healed in self.healed_tests:
                        f.write(f"| `{healed['test_title']}` | `{healed['target_file']}` | {healed['attempt']} | {healed['patch_summary']} |\n")
                    f.write("\n")

                if self.unresolved_scripts:
                    f.write("### ⚠️ Scripts Não Resolvidos / Pendentes de Revisão Humana\n\n")
                    f.write("> [!WARNING]\n")
                    f.write("> O SMA esgotou as tentativas de cura sem validação com sucesso dos testes abaixo. É necessária intervenção humana.\n\n")
                    f.write("| Teste | Arquivo Alvo | Motivo | Diagnóstico / Última Rejeição |\n")
                    f.write("| :--- | :--- | :--- | :--- |\n")
                    for pending in self.unresolved_scripts:
                        last_details = "N/A"
                        if pending.get("history"):
                            last_details = pending["history"][-1].get("details", "Teste continuou falhando na validação")
                        f.write(f"| `{pending['test_title']}` | `{pending.get('target_file') or 'N/A'}` | {pending.get('reason', 'N/A')} | {last_details} |\n")
                    f.write("\n")
        except Exception as e:
            print(f"⚠️ [Orchestrator] Não foi possível escrever no GITHUB_STEP_SUMMARY: {e}")
