import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.git_manager import GitManager
from agents.verifier_agent import VerifierAgent
from agents.analyst_agent import AnalystAgent
from config import AUTOMATION_DIR


class TestGitManagerAndPathResolution(unittest.TestCase):
    def setUp(self):
        self.git_manager = GitManager(repo_dir=Path("."))

    def test_branch_naming_standards_without_env(self):
        with patch.dict(os.environ, {}, clear=True):
            branch = self.git_manager.get_healing_branch_name("crd")
            self.assertTrue(branch.startswith("fix/self-healing/crd-"))
            # Confirm no illegal characters
            self.assertNotIn(" ", branch)

    def test_branch_naming_standards_with_ci_run_id(self):
        with patch.dict(os.environ, {"GITHUB_RUN_ID": "42433832120"}):
            branch = self.git_manager.get_healing_branch_name("crd")
            self.assertEqual(branch, "fix/self-healing/crd-run-42433832120")

    def test_session_branch_unification(self):
        with patch.dict(os.environ, {"GITHUB_RUN_ID": "99999"}):
            with patch.object(self.git_manager, "is_git_repository", return_value=False):
                b1 = self.git_manager.ensure_session_branch("crd")
                b2 = self.git_manager.ensure_session_branch("crd")
                self.assertEqual(b1, "fix/self-healing/crd-run-99999")
                self.assertEqual(b1, b2)

    @patch.object(GitManager, "run_cmd")
    def test_surgical_commit_file_adds_only_target_file(self, mock_run_cmd):
        mock_proc = MagicMock()
        mock_proc.returncode = 0
        mock_proc.stdout = ""
        mock_proc.stderr = ""
        mock_run_cmd.return_value = mock_proc

        with patch.object(self.git_manager, "is_git_repository", return_value=True):
            target = Path("pages/CreditCardsPage.ts")
            success = self.git_manager.commit_file(target, "fix(e2e): update selector")

        self.assertTrue(success)
        # Check that git add was called with pages/CreditCardsPage.ts and NOT "."
        add_call = [call for call in mock_run_cmd.call_args_list if "add" in call[0][0]]
        self.assertTrue(len(add_call) >= 1)
        add_args = add_call[0][0][0]
        self.assertIn("add", add_args)
        self.assertNotIn(".", add_args)
        self.assertTrue(any("CreditCardsPage.ts" in str(arg) for arg in add_args))

    def test_verifier_resolves_relative_file_to_automation_dir(self):
        verifier = VerifierAgent()
        resolved = verifier._resolve_target_file("tests/credit_cards.spec.ts")
        self.assertTrue(resolved.is_absolute())
        self.assertEqual(resolved.name, "credit_cards.spec.ts")

    def test_analyst_resolves_canonical_path(self):
        analyst = AnalystAgent()
        failure_mock = MagicMock()
        failure_mock.file_path = "tests/credit_cards.spec.ts"
        resolved = analyst._resolve_canonical_path("credit_cards.spec.ts", None, failure_mock)
        self.assertTrue(resolved.is_absolute())
        self.assertEqual(resolved.name, "credit_cards.spec.ts")


if __name__ == "__main__":
    unittest.main()
