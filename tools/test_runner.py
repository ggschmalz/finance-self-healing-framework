import json
import re
import sys
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import AUTOMATION_DIR, TEST_RESULTS_JSON


@dataclass
class TestFailure:
    title: str = ""
    file_path: str = ""
    line_number: Optional[int] = None
    error_message: str = ""
    stack_trace: str = ""
    snippet: str = ""
    screenshot_path: Optional[str] = None
    trace_path: Optional[str] = None


@dataclass
class TestRunResult:
    passed: bool
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    failures: List[TestFailure] = field(default_factory=list)
    raw_stdout: str = ""
    raw_stderr: str = ""


class PlaywrightTestRunner:
    def __init__(self, working_dir: Path = AUTOMATION_DIR):
        self.working_dir = Path(working_dir)
        self.results_json_path = self.working_dir / "playwright-report" / "test-results.json"

    def run_tests(self, test_filter: Optional[str] = None, test_grep: Optional[str] = None) -> TestRunResult:
        """
        Executes Playwright tests and parses results from JSON report.
        """
        cmd = ["npx", "playwright", "test"]
        if test_filter and test_filter.strip():
            cmd.append(test_filter.strip())
        if test_grep and test_grep.strip():
            # Playwright -g treats the argument as a regular expression.
            # Metacharacters like '[', ']' (common in test titles like '[US-CRD-01]')
            # must be escaped to avoid regex SyntaxError in Playwright's RegExp engine.
            escaped_grep = re.sub(r'([.\+*?^$(){}[\]|])', r'\\\1', test_grep.strip())
            cmd.extend(["-g", escaped_grep])

        # Remove stale JSON report before running so we never parse outdated results
        if self.results_json_path.exists():
            try:
                self.results_json_path.unlink()
            except Exception:
                pass

        # On Windows, npx is a .cmd script requiring shell=True.
        # On Linux/macOS (POSIX), shell=True with a list only executes cmd[0] ("npx"),
        # ignoring "playwright" and "test". Thus shell must be False on POSIX.
        use_shell = (sys.platform == "win32")

        result = subprocess.run(
            cmd,
            cwd=str(self.working_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=use_shell
        )

        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)

        failures, total_tests, passed_tests, failed_tests = self._parse_json_results()

        # If json file couldn't be parsed or has 0 failures but exit code != 0
        if result.returncode != 0 and not failures:
            failures.append(
                TestFailure(
                    title="Execution Failure",
                    error_message=result.stderr or result.stdout,
                    stack_trace=result.stderr
                )
            )
            failed_tests = len(failures)
            if total_tests == 0:
                total_tests = failed_tests

        # Guard rail: If 0 tests were executed/discovered, fail explicitly rather than false-positive passing
        if total_tests == 0 and not failures:
            failures.append(
                TestFailure(
                    title="Zero Tests Executed",
                    error_message=(
                        f"Nenhum teste foi localizado ou executado pelo Playwright com o filtro: '{test_filter or 'todos'}'. "
                        "Verifique se o nome do arquivo, diretório ou padrão de teste está correto."
                    ),
                    stack_trace=result.stderr or result.stdout
                )
            )
            total_tests = 1
            failed_tests = 1

        passed = (result.returncode == 0) and (len(failures) == 0) and (total_tests > 0)

        return TestRunResult(
            passed=passed,
            total_tests=total_tests,
            passed_tests=passed_tests,
            failed_tests=failed_tests,
            failures=failures,
            raw_stdout=result.stdout,
            raw_stderr=result.stderr
        )

    def _parse_json_results(self) -> tuple[List[TestFailure], int, int, int]:
        if not self.results_json_path.exists():
            return [], 0, 0, 0

        try:
            with open(self.results_json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return [], 0, 0, 0

        failures: List[TestFailure] = []

        suites = data.get("suites", [])
        self._extract_failures_from_suites(suites, failures)

        stats = data.get("stats", {})
        expected = int(stats.get("expected", 0))
        unexpected = int(stats.get("unexpected", 0))
        flaky = int(stats.get("flaky", 0))
        total_tests = expected + unexpected + flaky
        if total_tests == 0 and failures:
            total_tests = len(failures)
        passed_tests = expected + flaky
        failed_tests = len(failures) if failures else unexpected

        return failures, total_tests, passed_tests, failed_tests

    def _extract_failures_from_suites(self, suites: List[Dict[str, Any]], failures: List[TestFailure], parent_file: str = ""):
        for suite in suites:
            file_path = suite.get("file") or parent_file
            for spec in suite.get("specs", []):
                title = spec.get("title", "")
                line = spec.get("line")
                for test in spec.get("tests", []):
                    for result in test.get("results", []):
                        status = result.get("status")
                        if status in ("failed", "timedOut"):
                            error = result.get("error", {})
                            msg = error.get("message", "")
                            stack = error.get("stack", "")
                            snippet = error.get("snippet", "")

                            # Extract screenshot/trace attachment
                            screenshot = None
                            trace = None
                            for att in result.get("attachments", []):
                                if "screenshot" in att.get("name", "").lower():
                                    screenshot = att.get("path")
                                elif "trace" in att.get("name", "").lower():
                                    trace = att.get("path")

                            failures.append(
                                TestFailure(
                                    title=title,
                                    file_path=file_path,
                                    line_number=line,
                                    error_message=msg,
                                    stack_trace=stack,
                                    snippet=snippet,
                                    screenshot_path=screenshot,
                                    trace_path=trace
                                )
                            )

            # Recursive traversal for nested suites
            if "suites" in suite:
                self._extract_failures_from_suites(suite["suites"], failures, parent_file=file_path)
