import os
from pathlib import Path

# Paths
FRAMEWORK_DIR = Path(__file__).resolve().parent
BASE_DIR = Path(os.getenv("BASE_DIR", str(FRAMEWORK_DIR.parent)))

# Target automation repository / folder (defaults to sibling finance-app-test-automation or automation)
DEFAULT_AUTOMATION_DIR = BASE_DIR / "finance-app-test-automation"
FALLBACK_AUTOMATION_DIR = FRAMEWORK_DIR / "fixtures" / "automation"

env_auto = os.getenv("AUTOMATION_DIR")
if env_auto and Path(env_auto).exists():
    AUTOMATION_DIR = Path(env_auto)
elif DEFAULT_AUTOMATION_DIR.exists():
    AUTOMATION_DIR = DEFAULT_AUTOMATION_DIR
elif (BASE_DIR / "automation").exists():
    AUTOMATION_DIR = BASE_DIR / "automation"
elif FALLBACK_AUTOMATION_DIR.exists():
    AUTOMATION_DIR = FALLBACK_AUTOMATION_DIR
else:
    AUTOMATION_DIR = Path(env_auto) if env_auto else DEFAULT_AUTOMATION_DIR
PLAYWRIGHT_REPORT_DIR = AUTOMATION_DIR / "playwright-report"
TEST_RESULTS_JSON = PLAYWRIGHT_REPORT_DIR / "test-results.json"
PAGES_DIR = AUTOMATION_DIR / "pages"
TESTS_DIR = AUTOMATION_DIR / "tests"

# Logs Directory for Execution Telemetry
import tempfile

DEFAULT_LOGS_DIR = FRAMEWORK_DIR / "logs"
try:
    DEFAULT_LOGS_DIR.mkdir(parents=True, exist_ok=True)
    probe_file = DEFAULT_LOGS_DIR / ".probe"
    probe_file.write_text("ok", encoding="utf-8")
    probe_file.unlink()
    LOGS_DIR = DEFAULT_LOGS_DIR
except Exception:
    LOGS_DIR = Path(tempfile.gettempdir()) / "finance_self_healing_logs"
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Product & Ground Truth Specifications Paths (Base da Verdade)
DEFAULT_PRODUCT_DIR = BASE_DIR / "finance-app-product"
FALLBACK_PRODUCT_DIR = FRAMEWORK_DIR / "fixtures" / "product"

env_product = os.getenv("PRODUCT_DIR")
if env_product and Path(env_product).exists() and (Path(env_product) / "traceability_matrix.json").exists():
    PRODUCT_DIR = Path(env_product)
elif DEFAULT_PRODUCT_DIR.exists() and (DEFAULT_PRODUCT_DIR / "traceability_matrix.json").exists():
    PRODUCT_DIR = DEFAULT_PRODUCT_DIR
elif FALLBACK_PRODUCT_DIR.exists() and (FALLBACK_PRODUCT_DIR / "traceability_matrix.json").exists():
    PRODUCT_DIR = FALLBACK_PRODUCT_DIR
else:
    PRODUCT_DIR = Path(env_product) if env_product else DEFAULT_PRODUCT_DIR

TRACEABILITY_MATRIX_PATH = PRODUCT_DIR / "traceability_matrix.json"
REQUIREMENTS_DIR = PRODUCT_DIR / "requirements"
SPECIFICATIONS_DIR = PRODUCT_DIR / "specifications"
SYSTEM_UNDER_TEST_DIR = PRODUCT_DIR / "system-under-test"

# LLM Configuration (Agnostic Multi-Provider Support)
# Supported providers: 'gemini', 'openai', 'claude', 'copilot' (or 'github'), 'custom'
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()

# API Keys & Tokens
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY", "")

COPILOT_API_KEY = os.getenv("COPILOT_API_KEY") or os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN", "")
COPILOT_BASE_URL = os.getenv("COPILOT_BASE_URL") or os.getenv("GITHUB_MODELS_BASE_URL", "https://models.inference.ai.azure.com")

# Default model resolution based on provider
def get_default_model(provider: str) -> str:
    defaults = {
        "gemini": "gemini-3.1-flash-lite",
        "openai": "gpt-4o",
        "claude": "claude-3-5-sonnet-20241022",
        "anthropic": "claude-3-5-sonnet-20241022",
        "copilot": "gpt-4o",
        "github": "gpt-4o",
        "github-models": "gpt-4o",
        "custom": "local-model"
    }
    return defaults.get(provider.lower(), "gpt-4o")

MODEL_NAME = os.getenv(
    "SELF_HEALING_MODEL",
    os.getenv("LLM_MODEL", get_default_model(LLM_PROVIDER))
)

# Self-Healing loop parameters
MAX_HEALING_ATTEMPTS = int(os.getenv("MAX_HEALING_ATTEMPTS", "2"))
MIN_HEALING_CONFIDENCE = float(os.getenv("MIN_HEALING_CONFIDENCE", "0.70"))
AUTO_CREATE_PR = os.getenv("AUTO_CREATE_PR", "true").lower() in ("true", "1", "yes")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
RUN_FULL_SUITE_ON_PROMOTE = os.getenv("RUN_FULL_SUITE_ON_PROMOTE", "true").lower() in ("true", "1", "yes")
