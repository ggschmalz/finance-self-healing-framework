import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import BASE_DIR


class GitManager:
    def __init__(self, repo_dir=BASE_DIR):
        self.repo_dir = repo_dir

    def run_cmd(self, cmd: list) -> subprocess.CompletedProcess:
        return subprocess.run(
            cmd,
            cwd=str(self.repo_dir),
            capture_output=True,
            text=True,
            shell=True
        )

    def create_healing_branch(self, test_name: str) -> str:
        safe_name = "".join(c if c.isalnum() else "-" for c in test_name).strip("-")[:30]
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        branch_name = f"self-healing/{safe_name}-{timestamp}"

        self.run_cmd(["git", "checkout", "-b", branch_name])
        return branch_name

    def commit_changes(self, message: str) -> bool:
        self.run_cmd(["git", "add", "."])
        res = self.run_cmd(["git", "commit", "-m", message])
        return res.returncode == 0

    def push_and_create_pr(self, branch: str, title: str, body: str) -> Optional[str]:
        # Push branch to remote
        push_res = self.run_cmd(["git", "push", "-u", "origin", branch])
        if push_res.returncode != 0:
            print(f"[GitManager] Aviso: Não foi possível realizar o git push: {push_res.stderr}")
            return None

        # Create PR using GitHub CLI if available
        pr_cmd = [
            "gh", "pr", "create",
            "--title", title,
            "--body", body,
            "--head", branch
        ]
        pr_res = self.run_cmd(pr_cmd)
        if pr_res.returncode == 0:
            pr_url = pr_res.stdout.strip()
            print(f"[GitManager] Pull Request aberto com sucesso: {pr_url}")
            return pr_url
        else:
            print(f"[GitManager] gh CLI não disponível ou falhou: {pr_res.stderr}")
            return None
