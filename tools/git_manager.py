import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import BASE_DIR, AUTOMATION_DIR


class GitManager:
    """
    Gerenciador de Versionamento e Pull Requests:
    Responsável por isolar patches de autocura em branches padronizadas,
    realizar staging cirúrgico de arquivos e abrir/atualizar Pull Requests
    com telemetria e rastreabilidade contra a branch base correta.
    """

    def __init__(self, repo_dir=None):
        if repo_dir is not None:
            self.repo_dir = Path(repo_dir)
        elif (AUTOMATION_DIR / ".git").exists():
            self.repo_dir = AUTOMATION_DIR
        else:
            self.repo_dir = BASE_DIR

        self.session_branch: Optional[str] = None
        self.base_branch: Optional[str] = None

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

    def get_current_branch(self) -> str:
        """
        Identifica a branch ativa no repositório. Em caso de detached HEAD (típico no CI),
        utiliza variáveis de ambiente de contexto (AUTOMATION_REF, GITHUB_HEAD_REF, GITHUB_REF_NAME).
        """
        if not self.is_git_repository():
            return "main"

        res = self.run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"])
        branch = res.stdout.strip()
        if branch and branch != "HEAD":
            return branch

        # Fallback para ambiente de CI / detached HEAD
        env_ref = (
            os.getenv("AUTOMATION_REF")
            or os.getenv("GITHUB_HEAD_REF")
            or os.getenv("GITHUB_REF_NAME")
            or "main"
        )
        return env_ref.replace("refs/heads/", "").strip()

    def get_healing_branch_name(self, scope: str = "e2e") -> str:
        """
        Gera nome de branch estritamente em conformidade com BRANCH_NAMING_STANDARDS.md:
        fix/self-healing/<modulo-ou-escopo>-<identificador>
        """
        safe_scope = "".join(c if c.isalnum() else "-" for c in scope).strip("-").lower() or "e2e"
        run_id = os.getenv("GITHUB_RUN_ID")
        if run_id:
            return f"fix/self-healing/{safe_scope}-run-{run_id}"

        timestamp = datetime.now().strftime("%Y%m%d-%H%M")
        return f"fix/self-healing/{safe_scope}-{timestamp}"

    def ensure_session_branch(self, scope: str = "e2e") -> str:
        """
        Garante uma única branch de sessão para todas as curas da mesma rodada de execução,
        evitando fragmentação e criação de branches separadas para cada teste.
        """
        if self.session_branch:
            return self.session_branch

        self.base_branch = self.get_current_branch()
        self.session_branch = self.get_healing_branch_name(scope)

        if not self.is_git_repository():
            print(f"[GitManager] Repositório Git não detectado em {self.repo_dir}. Pulando checkout de branch.")
            return self.session_branch

        # Verifica se branch já existe localmente
        check_res = self.run_cmd(["git", "branch", "--list", self.session_branch])
        if self.session_branch in check_res.stdout:
            self.run_cmd(["git", "checkout", self.session_branch])
            print(f"[GitManager] Retomada branch de sessão existente: {self.session_branch}")
        else:
            res = self.run_cmd(["git", "checkout", "-b", self.session_branch])
            if res.returncode == 0:
                print(f"[GitManager] Branch de sessão criada: {self.session_branch} (base: {self.base_branch})")
            else:
                print(f"[GitManager] Aviso ao criar branch '{self.session_branch}': {res.stderr.strip()}")

        return self.session_branch

    def create_healing_branch(self, test_name: str) -> str:
        """
        Método legado compatível: delega para ensure_session_branch garantindo conformidade.
        """
        scope = "e2e"
        t = test_name.lower()
        if "crd" in t or "credit" in t or "fatura" in t:
            scope = "crd"
        elif "trn" in t or "transac" in t:
            scope = "trn"
        elif "dsh" in t or "dash" in t:
            scope = "dsh"
        elif "cfg" in t or "setting" in t:
            scope = "cfg"
        elif "usr" in t or "user" in t:
            scope = "usr"
        elif "aut" in t or "auth" in t:
            scope = "aut"
        elif "hom" in t or "home" in t or "menu" in t:
            scope = "hom"

        return self.ensure_session_branch(scope=scope)

    def checkout_branch_from_base(self, branch_name: str) -> str:
        """
        Cria ou reseta uma branch diretamente a partir da base_branch (ex: para PRs
        de revisão manual humana de candidatos não validados).
        """
        if not self.base_branch:
            self.base_branch = self.get_current_branch()

        if not self.is_git_repository():
            return branch_name

        res = self.run_cmd(["git", "checkout", "-B", branch_name, self.base_branch])
        if res.returncode == 0:
            print(f"[GitManager] Branch de revisão criada: {branch_name} (base: {self.base_branch})")
        else:
            print(f"[GitManager] Aviso ao criar branch '{branch_name}': {res.stderr.strip()}")
        return branch_name

    def checkout_branch(self, branch_name: str) -> bool:
        if not self.is_git_repository() or not branch_name:
            return False
        res = self.run_cmd(["git", "checkout", branch_name])
        return res.returncode == 0

    def _ensure_git_user_config(self):
        check_name = self.run_cmd(["git", "config", "user.name"])
        if not check_name.stdout.strip():
            self.run_cmd(["git", "config", "user.name", "github-actions[bot]"])
        check_email = self.run_cmd(["git", "config", "user.email"])
        if not check_email.stdout.strip():
            self.run_cmd(["git", "config", "user.email", "github-actions[bot]@users.noreply.github.com"])

    def commit_file(self, file_path: Union[str, Path], message: str) -> bool:
        """
        Staging cirúrgico obrigatório: adiciona estritamente o arquivo curado especificado,
        impedindo inclusão acidental de node_modules, relatórios e traces.
        """
        if not self.is_git_repository():
            print("[GitManager] Repositório Git não detectado. Mudanças preservadas localmente no disco.")
            return True

        self._ensure_git_user_config()

        target_p = Path(file_path).resolve()
        try:
            rel_path = target_p.relative_to(self.repo_dir.resolve())
            file_arg = str(rel_path).replace("\\", "/")
        except Exception:
            file_arg = target_p.name

        add_res = self.run_cmd(["git", "add", file_arg])
        if add_res.returncode != 0:
            print(f"[GitManager] Aviso ao adicionar '{file_arg}': {add_res.stderr.strip()}")

        res = self.run_cmd(["git", "commit", "-m", message])
        if res.returncode == 0:
            print(f"[GitManager] Commit cirúrgico realizado: {message} ({file_arg})")
            return True
        else:
            print(f"[GitManager] Commit não realizado (sem alterações pendentes ou erro): {res.stderr.strip()}")
            return False

    def commit_changes(self, message: str, files: Optional[List[Union[str, Path]]] = None) -> bool:
        """
        Commit cirúrgico de múltiplos arquivos ou fallback controlado.
        """
        if not self.is_git_repository():
            print("[GitManager] Repositório Git não detectado. Mudanças preservadas localmente no disco.")
            return True

        self._ensure_git_user_config()

        if files:
            for f in files:
                p = Path(f).resolve()
                try:
                    rel = p.relative_to(self.repo_dir.resolve())
                    arg = str(rel).replace("\\", "/")
                except Exception:
                    arg = p.name
                self.run_cmd(["git", "add", arg])
        else:
            # Fallback seguro: adiciona apenas arquivos ts em pages e tests
            self.run_cmd(["git", "add", "pages/*.ts", "tests/*.spec.ts", "tests/*.ts"])

        res = self.run_cmd(["git", "commit", "-m", message])
        if res.returncode == 0:
            print(f"[GitManager] Commit realizado com sucesso: {message}")
            return True
        else:
            print(f"[GitManager] Commit não realizado (sem alterações pendentes ou erro): {res.stderr.strip()}")
            return False

    def push_and_create_pr(
        self,
        branch: Optional[str] = None,
        base: Optional[str] = None,
        title: str = "",
        body: str = ""
    ) -> Optional[str]:
        """
        Envia a branch padronizada ao repositório remoto e abre/atualiza Pull Request
        referenciando explicitamente a branch base (--base).
        """
        if not self.is_git_repository():
            return None

        target_branch = branch or self.session_branch or "main"
        target_base = base or self.base_branch or "main"

        # Push branch to remote
        push_res = self.run_cmd(["git", "push", "-u", "origin", target_branch])
        if push_res.returncode != 0:
            print(f"[GitManager] Aviso: Não foi possível realizar o git push: {push_res.stderr.strip()}")
            return None

        # Create PR using GitHub CLI if available
        pr_cmd = [
            "gh", "pr", "create",
            "--title", title,
            "--body", body,
            "--base", target_base,
            "--head", target_branch
        ]
        pr_res = self.run_cmd(pr_cmd)
        if pr_res.returncode == 0:
            pr_url = pr_res.stdout.strip()
            print(f"[GitManager] Pull Request aberto com sucesso: {pr_url} (base: {target_base})")
            return pr_url
        else:
            err_msg = pr_res.stderr.strip()
            if "already exists" in err_msg.lower():
                print(f"[GitManager] Pull Request para '{target_branch}' já existe. Atualizando corpo...")
                edit_cmd = ["gh", "pr", "edit", target_branch, "--title", title, "--body", body]
                self.run_cmd(edit_cmd)
                view_res = self.run_cmd(["gh", "pr", "view", target_branch, "--json", "url", "--jq", ".url"])
                if view_res.returncode == 0 and view_res.stdout.strip():
                    return view_res.stdout.strip()
                return f"https://github.com/pulls (atualizado: {target_branch})"

            print(f"[GitManager] gh CLI retorno: {err_msg}")
            return None

    def merge_pr(self, branch: Optional[str] = None, base: Optional[str] = None) -> bool:
        """
        Realiza o merge de um Pull Request validado na branch base (main) e remove a branch remota.
        """
        if not self.is_git_repository():
            return False

        target_branch = branch or self.session_branch
        target_base = base or self.base_branch or "main"
        if not target_branch or target_branch == target_base:
            return False

        merge_res = self.run_cmd(["gh", "pr", "merge", target_branch, "--merge", "--delete-branch"])
        if merge_res.returncode == 0:
            print(f"[GitManager] Pull Request da branch '{target_branch}' mergeado com sucesso em '{target_base}'!")
            return True

        print(f"[GitManager] Fallback: realizando merge via Git para '{target_branch}' -> '{target_base}'...")
        self._ensure_git_user_config()
        self.run_cmd(["git", "fetch", "origin", target_branch])
        self.run_cmd(["git", "checkout", target_base])
        self.run_cmd(["git", "pull", "origin", target_base])
        git_merge = self.run_cmd([
            "git", "merge", "--no-ff", f"origin/{target_branch}",
            "-m", f"Merge pull request from {target_branch} (Auto-Merged by Self-Healing Pipeline)"
        ])
        if git_merge.returncode == 0:
            push_res = self.run_cmd(["git", "push", "origin", target_base])
            self.run_cmd(["git", "push", "origin", "--delete", target_branch])
            return push_res.returncode == 0
        return False
