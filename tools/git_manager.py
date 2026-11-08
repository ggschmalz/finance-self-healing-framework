import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import BASE_DIR, AUTOMATION_DIR


class GitManager:
    """
    Gerenciador de Versionamento e Pull Requests:
    Responsável por isolar patches de autocura em branches dedicadas,
    commitar modificações e abrir Pull Requests com telemetria detalhada.
    """

    def __init__(self, repo_dir=None):
        if repo_dir is not None:
            self.repo_dir = repo_dir
        elif (AUTOMATION_DIR / ".git").exists():
            self.repo_dir = AUTOMATION_DIR
        else:
            self.repo_dir = BASE_DIR

    def run_cmd(self, cmd: list) -> subprocess.CompletedProcess:
        use_shell = (sys.platform == "win32")
        return subprocess.run(
            cmd,
            cwd=str(self.repo_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            shell=use_shell
        )

    def is_git_repository(self) -> bool:
        res = self.run_cmd(["git", "rev-parse", "--is-inside-work-tree"])
        return res.returncode == 0

    def create_healing_branch(self, test_name: str) -> str:
        safe_name = "".join(c if c.isalnum() else "-" for c in test_name).strip("-")[:30]
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        branch_name = f"self-healing/{safe_name}-{timestamp}"

        if not self.is_git_repository():
            print(f"[GitManager] Repositório Git não detectado em {self.repo_dir}. Pulando checkout de branch.")
            return branch_name

        # Em CI: se já estiver em um PR (GITHUB_HEAD_REF), pode commitar diretamente ou na branch de cura
        res = self.run_cmd(["git", "checkout", "-b", branch_name])
        if res.returncode == 0:
            print(f"[GitManager] Branch criada: {branch_name}")
        else:
            print(f"[GitManager] Aviso ao criar branch '{branch_name}': {res.stderr.strip()}")
        return branch_name

    def _ensure_git_user_config(self):
        check_name = self.run_cmd(["git", "config", "user.name"])
        if not check_name.stdout.strip():
            self.run_cmd(["git", "config", "user.name", "github-actions[bot]"])
        check_email = self.run_cmd(["git", "config", "user.email"])
        if not check_email.stdout.strip():
            self.run_cmd(["git", "config", "user.email", "github-actions[bot]@users.noreply.github.com"])

    def commit_changes(self, message: str) -> bool:
        if not self.is_git_repository():
            print("[GitManager] Repositório Git não detectado. Mudanças preservadas localmente no disco.")
            return True

        self._ensure_git_user_config()
        self.run_cmd(["git", "add", "."])
        res = self.run_cmd(["git", "commit", "-m", message])
        if res.returncode == 0:
            print(f"[GitManager] Commit realizado com sucesso: {message}")
            return True
        else:
            print(f"[GitManager] Commit não realizado (sem alterações pendentes ou erro): {res.stderr.strip()}")
            return False

    def push_and_create_pr(self, branch: str, title: str, body: str) -> Optional[str]:
        if not self.is_git_repository():
            return None

        # Push branch to remote
        push_res = self.run_cmd(["git", "push", "-u", "origin", branch])
        if push_res.returncode != 0:
            print(f"[GitManager] Aviso: Não foi possível realizar o git push: {push_res.stderr.strip()}")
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
            print(f"[GitManager] gh CLI não disponível ou falhou ao criar PR: {pr_res.stderr.strip()}")
            return None
