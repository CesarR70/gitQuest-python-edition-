"""Shared game state services: fake filesystem, repos, remote server."""

from __future__ import annotations

from typing import Dict, List, Optional

from .filesystem import FileSystem, normpath
from .repository import Commit, Repository


class RemoteRepo:
    """A simulated remote repository maintained on the company's server."""

    def __init__(self, url: str):
        self.url = url
        self.branches: Dict[str, str] = {}
        self.commits: Dict[str, Commit] = {}

    def tip(self, branch: str) -> Optional[str]:
        return self.branches.get(branch)

    def tree_of(self, hash_: str) -> Dict[str, str]:
        return dict(self.commits[hash_].tree) if hash_ in self.commits else {}

    def add_commit(self, commit: Commit, branch: str) -> None:
        self.commits[commit.hash] = commit
        self.branches[branch] = commit.hash

    def copy_from(self, local: Repository, branch: str) -> bool:
        """Copy local commits for ``branch`` into the remote.

        Returns True when the push is a fast-forward.
        """
        tip = local.branches.get(branch)
        if tip is None:
            return False
        remote_tip = self.tip(branch)
        if remote_tip is not None:
            # remote tip must be an ancestor of the local tip.
            ancestors = set()
            stack = [tip]
            while stack:
                h = stack.pop()
                if h in ancestors:
                    continue
                ancestors.add(h)
                for p in local.commits[h].parents:
                    stack.append(p)
            if remote_tip not in ancestors:
                return False
        # Copy all commits reachable from the local tip.
        ancestors = set()
        stack = [tip]
        while stack:
            h = stack.pop()
            if h in ancestors:
                continue
            ancestors.add(h)
            for p in local.commits[h].parents:
                stack.append(p)
        for h in ancestors:
            self.commits[h] = local.commits[h]
        self.branches[branch] = tip
        return True


class RemoteServer:
    """Holds the company's remote repositories, keyed by URL."""

    def __init__(self):
        self._repos: Dict[str, RemoteRepo] = {}

    def get(self, url: str) -> RemoteRepo:
        if url not in self._repos:
            self._repos[url] = RemoteRepo(url)
        return self._repos[url]

    def seed(self, url: str, branch: str, commits: List[Commit]) -> None:
        repo = self.get(url)
        for commit in commits:
            repo.commits[commit.hash] = commit
        repo.branches[branch] = commits[-1].hash if commits else None


class GameState:
    """The simulated workstation. Holds the filesystem and all repos."""

    def __init__(self, hostname: str = "dev-workstation", username: str = "rookie"):
        self.hostname = hostname
        self.username = username
        self.fs = FileSystem()
        self.cwd = normpath(f"/home/{username}")
        self.repos: Dict[str, Repository] = {}
        self.server = RemoteServer()
        # A one-shot hook the chapter uses to make the remote move ahead of
        # the player (simulating a coworker pushing from another machine).
        self.pending_remote_update: Optional[dict] = None

        # Pre-seed the filesystem.
        self.reset_workspace()

    # -- workspace -----------------------------------------------------------

    def reset_workspace(self) -> None:
        """Rebuild a fresh workstation for a chapter (or game start)."""
        self.fs = FileSystem()
        self.repos = {}
        self.server = RemoteServer()
        self.pending_remote_update = None
        self.cwd = normpath(f"/home/{self.username}")
        self._reset_workspace()

    def _reset_workspace(self) -> None:
        """A working directory pre-populated for the first chapter."""
        home = normpath(f"/home/{self.username}")
        project_dir = normpath(f"{home}/projects/acme-webapp")
        self.fs.mkdir(project_dir)
        readme = normpath(f"{project_dir}/README.md")
        content = (
            "# acme-webapp\n\n"
            "An in-development web application for the product team.\n"
            "Current development priority: the login flow.\n"
        )
        self.fs.write_file(readme, content)
        self.fs.mkdir(normpath(f"{project_dir}/src"))
        src = normpath(f"{project_dir}/src/main.py")
        self.fs.write_file(src, "# acme-webapp services\nprint('hello')\n")

    def apply_cwd(self) -> None:
        self.cwd = normpath(self.cwd)

    def cd(self, path: str) -> str:
        target = normpath(
            f"{self.cwd}/{path}" if not path.startswith("/") else path
        )
        if path == "~" or path == "~/":
            target = normpath(f"/home/{self.username}")
        elif path.startswith("~/"):
            target = normpath(normpath(f"/home/{self.username}/{path[2:]}"))
        if not self.fs.exists(target):
            raise FileNotFoundError(target)
        if not self.fs.is_dir(target):
            raise NotADirectoryError(target)
        self.cwd = normpath(target)
        return self.cwd

    def pwd(self) -> str:
        return self.cwd

    def repo_at(self, path: Optional[str] = None) -> Optional[Repository]:
        """Find the repository rooted at the longest path prefix of `path`."""
        path = normpath(path if path else self.cwd)
        best_repo: Optional[Repository] = None
        for root, repo in self.repos.items():
            if repo.is_inside(path):
                if best_repo is None or len(root) > len(best_repo.root):
                    best_repo = repo
        return best_repo

    def get_repo(self, root: str) -> Repository:
        root = normpath(root)
        if root not in self.repos:
            repo = Repository(root, self.fs, self.username)
            self.repos[root] = repo
        return self.repos[root]

    def git_root(self) -> str:
        """Root of the repo containing the cwd (or the cwd itself)."""
        repo = self.repo_at()
        return repo.root if repo else self.cwd

    # -- helpers --------------------------------------------------------------

    def inject_pending_remote_update(self) -> None:
        """Push a scripted 'coworker' commit to a remote right now."""
        pending = self.pending_remote_update
        if not pending:
            return
        self.pending_remote_update = None
        url = pending["url"]
        branch = pending.get("branch", "main")
        remote = self.server.get(url)
        tip = remote.tip(branch)
        base_tree = dict(remote.tree_of(tip)) if tip else {}
        base_tree.update(pending.get("changes", {}))
        parent_tree = dict(remote.tree_of(tip)) if tip else {}
        new_commit = Commit(
            hash=f"{url[-8:]}{len(remote.commits) + 1:02d}",
            message=pending.get("message", "chore: update from remote"),
            author=pending.get("author", "coworker"),
            timestamp=_fake_timestamp(),
            parents=[tip] if tip else [],
            tree=base_tree,
        )
        remote.add_commit(new_commit, branch)


def _fake_timestamp() -> str:
    return "Sat Jan 22 11:42:00 2024 +0000"
