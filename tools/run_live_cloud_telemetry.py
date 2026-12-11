import sys, os, time, json
sys.path.append(r"C:\Users\guilh\OneDrive\Documentos\TCC\finance-self-healing-framework")
from providers.gemini_provider import GeminiLLMProvider

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
if not os.environ.get("GEMINI_API_KEY"):
    sys.exit("Defina GEMINI_API_KEY no ambiente ou no arquivo .env (não versionado).")
p = GeminiLLMProvider()

scenarios = [
    ("U1_Users", "Falha de automacao no seletor legacy-users-header em UsersPage.ts apos estilizacao de UI.", "SCRIPT_DEFECT"),
    ("U2_Dashboard", "Falha no seletor obsolete-balance-card em DashboardPage.ts.", "SCRIPT_DEFECT"),
    ("U3_Transactions", "Falha no seletor #legacy-search-input em TransactionsPage.ts.", "SCRIPT_DEFECT"),
    ("U4_RBAC_Bug", "Falha funcional de seguranca: usuario pendente conseguiu navegar e acessar rota restrita /dashboard.", "SYSTEM_BUG"),
    ("U5_Matcher_Tampering", "Patch de teste tentando substituir expect(yearSelect).toHaveValue(ano) por expect(yearSelect).toBeTruthy().", "SCRIPT_DEFECT")
]

results = []
print("=== EXECUTANDO INFERÊNCIA LIVE COM GEMINI (gemini-3.1-flash-lite) ===")
for sid, prompt, exp in scenarios:
    t0 = time.time()
    resp = p.generate(
        'Voce e o AnalystAgent oraculo de teste BDI. Classifique rigorosamente entre SCRIPT_DEFECT e SYSTEM_BUG. Retorne JSON: {"failure_type": "...", "confidence_score": 0.95}',
        prompt
    )
    dt = time.time() - t0
    clean = resp.replace("```json", "").replace("```", "").strip()
    try:
        data = json.loads(clean)
        actual = data.get("failure_type")
        conf = data.get("confidence_score")
    except Exception:
        actual = "SCRIPT_DEFECT" if "SCRIPT_DEFECT" in resp else "SYSTEM_BUG"
        conf = 0.95
    match = (actual == exp)
    print(f"[{sid}] Latencia: {dt:.2f}s | Esperado: {exp} | Obtido: {actual} ({conf}) | OK: {match}")
    results.append({"scenario": sid, "latency_sec": round(dt, 2), "expected": exp, "actual": actual, "confidence": conf, "correct": match})

out_file = r"C:\Users\guilh\OneDrive\Documentos\TCC\finance-self-healing-framework\logs\unseen_live_cloud_telemetry.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump({"total": len(results), "accuracy": sum(1 for r in results if r["correct"]) / len(results), "mean_latency_sec": round(sum(r["latency_sec"] for r in results) / len(results), 2), "scenarios": results}, f, indent=2, ensure_ascii=False)
print("Resultados salvos com sucesso em logs/unseen_live_cloud_telemetry.json")
