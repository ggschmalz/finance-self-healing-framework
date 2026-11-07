import argparse
import sys
from pathlib import Path

# Add parent and local path so module execution works in all contexts
sys.path.insert(0, str(Path(__file__).resolve().parent))

from orchestrator import SelfHealingOrchestrator


def main():
    parser = argparse.ArgumentParser(
        description="Self-Healing Multi-Agent System for Playwright E2E Tests (AI-Agnostic)"
    )
    parser.add_argument(
        "--test",
        type=str,
        default=None,
        help="Optional test spec filter (e.g. auth.spec.ts)"
    )
    parser.add_argument(
        "--provider",
        type=str,
        default=None,
        choices=["gemini", "openai", "claude", "copilot", "custom"],
        help="LLM provider: gemini, openai, claude, copilot (GitHub Models), or custom"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Optional model name override (e.g. gpt-4o, gemini-1.5-pro, claude-3-5-sonnet-20241022)"
    )
    args = parser.parse_args()

    orchestrator = SelfHealingOrchestrator(
        provider_name=args.provider,
        model=args.model
    )
    test_filter = args.test.strip() if args.test and args.test.strip() else None
    success = orchestrator.run_pipeline(test_filter=test_filter)

    if not success:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
