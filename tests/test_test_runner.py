import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.test_runner import PlaywrightTestRunner


class TestPlaywrightTestRunner(unittest.TestCase):
    @patch("subprocess.run")
    def test_run_tests_escapes_special_characters_in_test_grep(self, mock_subprocess_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = ""
        mock_subprocess_run.return_value = mock_result

        runner = PlaywrightTestRunner(working_dir=Path("."))

        # Test title with brackets and special characters
        test_title = "[US-CRD-01] Deve abrir o modal de nova fatura e exibir campos de descrição e vencimento"

        with patch.object(runner, "_parse_json_results", return_value=([], 1, 1, 0)):
            res = runner.run_tests(test_filter="credit_cards.spec.ts", test_grep=test_title)

        mock_subprocess_run.assert_called_once()
        cmd = mock_subprocess_run.call_args[0][0]
        self.assertIn("credit_cards.spec.ts", cmd)
        self.assertIn("-g", cmd)

        grep_idx = cmd.index("-g") + 1
        escaped_grep = cmd[grep_idx]
        self.assertTrue(escaped_grep.startswith(r"\[US-CRD-01\]"))
        self.assertTrue(res.passed)


if __name__ == "__main__":
    unittest.main()
