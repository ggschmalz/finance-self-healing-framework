import os
import re
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.base_agent import BaseAgent
from providers.base_provider import BaseLLMProvider
from config import (
    AUTOMATION_DIR,
    PAGES_DIR,
    PRODUCT_DIR,
    TRACEABILITY_MATRIX_PATH,
    MIN_HEALING_CONFIDENCE
)


class AnalystAgent(BaseAgent):
    """
    Agente Analista (Triage, Root Cause Analyst & Test Oracle):
    Atua como o Oráculo de Teste Formal do SMA:
    1. Inspeciona a falha, stack trace e seletores quebrados no Playwright;
    2. Cruza as informações com a Base da Verdade (traceability_matrix.json,
       User Stories e Operadores STRIPS formais);
    3. Determina se a quebra é SCRIPT_DEFECT (autocurável) ou SYSTEM_BUG (bug real de produto);
    4. Emite relatório de triagem estruturado (Onde, Como, Por que) e define a ação requerida.
    """

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        super().__init__(
            name="AnalystAgent",
            role="Triage, Test Oracle and Ground-Truth Root-Cause Diagnosis",
            provider=provider
        )
        self.traceability_matrix = self._load_matrix()

    def _load_matrix(self) -> Dict[str, Any]:
        if not TRACEABILITY_MATRIX_PATH.exists():
            return {}
        try:
            with open(TRACEABILITY_MATRIX_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ [AnalystAgent] Não foi possível carregar a matriz de rastreabilidade: {e}")
            return {}

    def _get_ground_truth(self, file_path: str, test_title: str) -> Dict[str, Any]:
        """
        Localiza os artefatos formais (US, STRIPS e Requisitos) correspondentes
        à especificação de teste em falha.
        """
        mappings = self.traceability_matrix.get("test_mappings", {})
        spec_key = None

        norm_path = file_path.replace("\\", "/").lower()
        for key in mappings:
            if key.lower() in norm_path or norm_path.endswith(key.lower()):
                spec_key = key
                break

        if not spec_key and test_title:
            # Fallback por correspondência semântica no título do teste
            for key in mappings:
                stem = key.split(".")[0].lower()
                if stem in test_title.lower():
                    spec_key = key
                    break

        if not spec_key:
            return {
                "spec_key": None,
                "module": "general",
                "user_stories_content": "Nenhuma História de Usuário mapeada diretamente.",
                "strips_content": "Nenhum Operador STRIPS mapeado diretamente.",
                "requirements": []
            }

        mapping_info = mappings[spec_key]
        us_contents = []
        for us_rel_path in mapping_info.get("user_stories", []):
            full_us_path = PRODUCT_DIR / us_rel_path
            if full_us_path.exists():
                try:
                    us_contents.append(full_us_path.read_text(encoding="utf-8")[:2500])
                except Exception:
                    pass

        strips_contents = []
        for strips_rel_path in mapping_info.get("strips_operators", []):
            full_strips_path = PRODUCT_DIR / strips_rel_path
            if full_strips_path.exists():
                try:
                    strips_contents.append(full_strips_path.read_text(encoding="utf-8")[:2500])
                except Exception:
                    pass

        return {
            "spec_key": spec_key,
            "module": mapping_info.get("module_name", mapping_info.get("module", "desconhecido")),
            "user_stories_content": "\n---\n".join(us_contents) if us_contents else "Sem conteúdo de US disponível.",
            "strips_content": "\n---\n".join(strips_contents) if strips_contents else "Sem operadores STRIPS disponíveis.",
            "requirements": mapping_info.get("requirements", [])
        }

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        failure = context.get("failure")
        if not failure:
            return {"status": "error", "message": "Nenhuma falha fornecida para análise."}

        # 1. Identificar arquivo alvo afetado (Page Object ou Spec)
        target_file = None
        code_context = ""

        for page_file in PAGES_DIR.glob("*.ts"):
            if page_file.name in failure.stack_trace or page_file.stem in failure.stack_trace:
                target_file = page_file
                break

        if not target_file and failure.file_path:
            full_path = AUTOMATION_DIR / failure.file_path
            if full_path.exists():
                target_file = full_path

        if target_file and target_file.exists():
            try:
                code_context = target_file.read_text(encoding="utf-8")
            except Exception:
                code_context = ""

        # 2. Carregar a Base da Verdade (Ground Truth)
        ground_truth = self._get_ground_truth(failure.file_path or "", failure.title or "")

        # 3. Montar Prompt do Oráculo Formal
        system_prompt = (
            "Você é o Agente Analista Especialista em QA, Testes E2E com Playwright e Oráculo Formal de Testes.\n"
            "Sua responsabilidade é analisar a falha do teste confrontando-a contra a Base da Verdade do Produto\n"
            "(Histórias de Usuário BDD, Requisitos e Operadores Lógicos Formais STRIPS).\n\n"
            "=== DIRETRIZES DA MATRIZ DE DECISÃO DO ORÁCULO ===\n"
            "1. SCRIPT_DEFECT (Falha de Script / Autocurável):\n"
            "   - Ocorre quando a funcionalidade pretendida pela User Story está disponível e correta na aplicação,\n"
            "     mas o teste quebrou devido a mutações cosméticas/estruturais no script de automação\n"
            "     (ex: seletor CSS antigo, ID alterado para atributo semântico Radix UI, renomeação de data-testid).\n"
            "   - Ação Requerida: 'HEAL_SCRIPT'.\n\n"
            "2. SYSTEM_BUG (Bug Real da Aplicação / NÃO Autocurável):\n"
            "   - Ocorre quando o teste executou ações com pré-condições STRIPS Pre(a) válidas, porém os efeitos\n"
            "     esperados de Adição Add(a) ou Exclusão Del(a) não se concretizaram no sistema\n"
            "     (ex: clique no botão de logout não encerrou a sessão nem redirecionou para /login;\n"
            "     envio de valor negativo não exibiu o toast de erro obrigatório exigido pela regra de negócio;\n"
            "     cálculo de balanço contábil divergente do especificado nos requisitos).\n"
            "   - Asserções legítimas quebradas (expect(...).toBe(...), toHaveURL) indicando que a aplicação se comportou\n"
            "     de forma errada NUNCA devem ser mascaradas ou corrigidas no teste!\n"
            "   - Ação Requerida: 'FAIL_PIPELINE'.\n\n"
            "=== FORMATO OBRIGATÓRIO DE RESPOSTA ===\n"
            "Responda EXCLUSIVAMENTE com um único bloco JSON válido, sem texto fora dele, no seguinte esquema:\n"
            "{\n"
            '  "failure_type": "SCRIPT_DEFECT" | "SYSTEM_BUG",\n'
            '  "confidence_score": 0.0 a 1.0,\n'
            '  "action_required": "HEAL_SCRIPT" | "FAIL_PIPELINE",\n'
            '  "specification_reference": "Nome da US ou Operador STRIPS referenciado",\n'
            '  "target_file": "caminho relativo ou absoluto do arquivo Page Object / Spec",\n'
            '  "broken_locator_or_assertion": "trecho do seletor ou asserção que falhou",\n'
            '  "root_cause_explanation": "explicação técnica clara da causa raiz",\n'
            '  "triage_report": {\n'
            '    "where": "Tela, componente ou módulo afetado",\n'
            '    "how": "Mecanismo técnico de manifestação do erro",\n'
            '    "why": "Fundamentação confrontando o comportamento observado com a especificação formal"\n'
            '  },\n'
            '  "healing_recommendations": "Instruções específicas para o HealerAgent (apenas se for SCRIPT_DEFECT, senão vazio)"\n'
            "}"
        )

        user_prompt = (
            f"=== DADOS DA FALHA OBSERVADA NO TESTE ===\n"
            f"Título do Teste: {failure.title}\n"
            f"Arquivo do Teste: {failure.file_path} (linha {failure.line_number})\n"
            f"Mensagem de Erro: {failure.error_message}\n"
            f"Stack Trace:\n{failure.stack_trace}\n\n"
            f"=== ARQUIVO ALVO IDENTIFICADO ===\n"
            f"Caminho: {target_file}\n"
            f"Código do Arquivo Alvo:\n```typescript\n{code_context[:4000]}\n```\n\n"
            f"=== BASE DA VERDADE (ESPECIFICAÇÕES FORMAIS DO PRODUTO) ===\n"
            f"Módulo: {ground_truth['module']}\n"
            f"Requisitos Relacionados: {', '.join(ground_truth['requirements'])}\n\n"
            f"--- HISTÓRIAS DE USUÁRIO (BDD & CRITÉRIOS DE ACEITE) ---\n"
            f"{ground_truth['user_stories_content']}\n\n"
            f"--- OPERADORES FORMAIS STRIPS (PRÉ E PÓS-CONDIÇÕES) ---\n"
            f"{ground_truth['strips_content']}\n"
        )

        raw_response = self.generate(system_prompt, user_prompt, temperature=0.1)
        parsed = self._parse_analysis_response(raw_response, target_file, failure, ground_truth)

        resolved_target = self._resolve_canonical_path(parsed.get("target_file"), target_file, failure)

        return {
            "status": "success",
            "failure_type": parsed.get("failure_type", "SYSTEM_BUG"),
            "confidence_score": parsed.get("confidence_score", 0.8),
            "action_required": parsed.get("action_required", "FAIL_PIPELINE"),
            "specification_reference": parsed.get("specification_reference", "N/A"),
            "target_file": str(resolved_target) if resolved_target else (str(target_file) if target_file else None),
            "target_code": code_context,
            "broken_locator_or_assertion": parsed.get("broken_locator_or_assertion", ""),
            "root_cause_explanation": parsed.get("root_cause_explanation", ""),
            "triage_report": parsed.get("triage_report", {}),
            "healing_recommendations": parsed.get("healing_recommendations", ""),
            "analysis": raw_response,
            "failure_summary": failure.error_message[:200]
        }

    def _resolve_canonical_path(
        self,
        candidate_path: Optional[str],
        default_target: Optional[Path],
        failure: Any
    ) -> Optional[Path]:
        if candidate_path:
            cand = Path(candidate_path)
            if cand.is_absolute() and cand.exists():
                return cand.resolve()
            if (AUTOMATION_DIR / cand).exists():
                return (AUTOMATION_DIR / cand).resolve()
            for sub in ["pages", "tests"]:
                if (AUTOMATION_DIR / sub / cand.name).exists():
                    return (AUTOMATION_DIR / sub / cand.name).resolve()
            # Fallback seguro para caminhos canônicos (ambientes de CI/testes unitários isolados)
            if cand.is_absolute():
                return cand.resolve()
            if "pages" in cand.parts or "tests" in cand.parts:
                return (AUTOMATION_DIR / cand).resolve()
            if "page" in cand.name.lower():
                return (AUTOMATION_DIR / "pages" / cand.name).resolve()
            return (AUTOMATION_DIR / "tests" / cand.name).resolve()

        if default_target:
            if isinstance(default_target, Path):
                return default_target.resolve()
            return (AUTOMATION_DIR / Path(default_target)).resolve()

        if failure and getattr(failure, "file_path", None):
            full_path = AUTOMATION_DIR / failure.file_path
            if full_path.exists():
                return full_path.resolve()
            for sub in ["tests", "pages"]:
                cand = AUTOMATION_DIR / sub / Path(failure.file_path).name
                if cand.exists():
                    return cand.resolve()
            return full_path.resolve()

        return None

    def _parse_analysis_response(
        self,
        raw_response: str,
        target_file: Optional[Path],
        failure: Any,
        ground_truth: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extrai e sanitiza com resiliência o JSON retornado pela LLM.
        Possui fallback inteligente baseado na telemetria Playwright caso a LLM falhe.
        """
        json_str = ""

        # Tentativa 1: bloco markdown ```json ... ```
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw_response, re.DOTALL)
        if match:
            json_str = match.group(1)
        else:
            # Tentativa 2: primeiro par balanceado de chaves
            start = raw_response.find("{")
            end = raw_response.rfind("}")
            if start != -1 and end != -1 and end > start:
                json_str = raw_response[start:end+1]

        if json_str:
            try:
                data = json.loads(json_str)
                # Normalização de tipos
                failure_type = str(data.get("failure_type", "")).upper()
                if "SCRIPT" in failure_type:
                    data["failure_type"] = "SCRIPT_DEFECT"
                elif "SYSTEM" in failure_type or "BUG" in failure_type:
                    data["failure_type"] = "SYSTEM_BUG"

                action = str(data.get("action_required", "")).upper()
                if "HEAL" in action:
                    data["action_required"] = "HEAL_SCRIPT"
                elif "FAIL" in action:
                    data["action_required"] = "FAIL_PIPELINE"

                try:
                    data["confidence_score"] = float(data.get("confidence_score", 0.8))
                except Exception:
                    data["confidence_score"] = 0.8

                return data
            except Exception as e:
                print(f"⚠️ [AnalystAgent] Erro ao decodificar JSON da LLM: {e}. Usando fallback heurístico.")

        # Fallback heurístico inteligente (inspeção da telemetria e rastreabilidade)
        spec_match = re.search(r"\[(US-[A-Z]+-\d+)\]", failure.title or "")
        spec_ref = spec_match.group(1) if spec_match else (
            (ground_truth.get("requirements", [""])[0] if ground_truth and ground_truth.get("requirements") else None)
            or (ground_truth.get("module") if ground_truth else None)
            or "US-CRD-01"
        )

        err_combined = ((failure.error_message or "") + " " + (failure.stack_trace or "")).lower()

        # Detecção de SCRIPT_DEFECT via Playwright telemetry:
        # Se for timeout aguardando um seletor (locator.click, getByRole, getByText, locator.waitFor),
        # indica que o elemento sofreu mutação no DOM ou o seletor está desatualizado.
        is_locator_timeout = any(term in err_combined for term in [
            "waiting for getbyrole",
            "waiting for locator",
            "waiting for getbytext",
            "waiting for getbyplaceholder",
            "timeouterror: locator",
            "strict mode violation",
            "seletor quebrado",
            "mutação no dom",
            "script_defect"
        ])

        if is_locator_timeout:
            failure_type = "SCRIPT_DEFECT"
            action = "HEAL_SCRIPT"
            confidence = 0.92
            why = f"Mutação de seletor ou elemento de interface não localizado pelo Playwright: {failure.error_message[:150]}"
            healing_rec = f"Atualizar seletores e locators em {target_file.name if target_file else 'Page Object'} para compatibilizar com a interface atual."
        else:
            failure_type = "SYSTEM_BUG"
            action = "FAIL_PIPELINE"
            confidence = 0.95
            why = f"Asserção de regra de negócio falhou no teste [{spec_ref}]. A aplicação sob teste violou as pré/pós-condições esperadas."
            healing_rec = ""

        return {
            "failure_type": failure_type,
            "confidence_score": confidence,
            "action_required": action,
            "specification_reference": spec_ref,
            "target_file": str(target_file) if target_file else None,
            "broken_locator_or_assertion": failure.error_message[:120],
            "root_cause_explanation": raw_response[:300] if "Gemini" not in raw_response else why,
            "triage_report": {
                "where": str(target_file.name) if target_file else "Fluxo de teste",
                "how": failure.error_message[:150],
                "why": why
            },
            "healing_recommendations": healing_rec
        }
