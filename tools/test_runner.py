import json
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
        self.working_dir = working_dir

    def run_tests(self, test_filter: Optional[str] = None) -> TestRunResult:
        """
        Executes Playwright tests and parses results from JSON report.
        """
        cmd = ["npx", "playwright", "test"]
        if test_filter:
            cmd.append(test_filter)

        # On Windows, npx might be a cmd script
        use_shell = True

        result = subprocess.run(
            cmd,
            cwd=str(self.working_dir),
            capture_output=True,
            text=True,
            shell=use_shell
        )

        failures = self._parse_json_results()

        # If json file couldn't be parsed or has 0 failures but exit code != 0
        if result.returncode != 0 and not failures:
            failures.append(
                TestFailure(
                    title="Execution Failure",
                    error_message=result.stderr or result.stdout,
                    stack_trace=result.stderr
                )
            )

        passed = (result.returncode == 0)

        return TestRunResult(
            passed=passed,
            total_tests=len(failures) if not passed else 1,
            failed_tests=len(failures),
            failures=failures,
            raw_stdout=result.stdout,
            raw_stderr=result.stderr
        )

    def _parse_json_results(self) -> List[TestFailure]:
        if not TEST_RESULTS_JSON.exists():
            return []

        try:
            with open(TEST_RESULTS_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return []

        failures: List[TestFailure] = []

        suites = data.get("suites", [])
        self._extract_failures_from_suites(suites, failures)

        return failures

    def _extract_failures_from_suites(self, suites: List[Dict[str, Any]], failures: List[TestFailure]):
        for suite in suites:
            file_path = suite.get("file", "")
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
                self._extract_failures_from_suites(suite["suites"], failures)
