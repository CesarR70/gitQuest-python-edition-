"""Chapter 7: Working With Remote Repositories"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath
from gitquest.repository import Commit

CLONE_URL = "git@git.acme.dev:acme/acme-infra.git"


def _setup(state) -> None:
    repo_root = normpath("/home/" + state.username + "/projects")
    state.cwd = repo_root
    remote = state.server.get(CLONE_URL)
    base = Commit(
        hash="a0a0a0a01",
        message="Initial commit",
        author="boss",
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-infra\nInternal infrastructure service.\n"},
    )
    remote.commits[base.hash] = base
    remote.branches["main"] = base.hash
    state.pending_remote_update = {
        "url": CLONE_URL,
        "branch": "main",
        "message": "chore: bump the release tag",
        "author": "coworker",
        "changes": {"README.md": "# acme-infra\nInternal infrastructure service.\nCo-worker's release bump.\n"},
    }


def _infra_repo_root(state) -> str:
    return normpath(f"/home/{state.username}/projects/acme-infra")


def _ch7_clone(ctx: EvalContext) -> bool:
    return _infra_repo_root(ctx.state) in ctx.state.repos


def _ch7_cd(ctx: EvalContext) -> bool:
    return ctx.state.cwd == _infra_repo_root(ctx.state)


def _ch7_remote(ctx: EvalContext) -> bool:
    return ctx.ran_command("git remote") and ctx.last_output.lower().find("origin") >= 0


def _ch7_commit(ctx: EvalContext) -> bool:
    repo_root = _infra_repo_root(ctx.state)
    repo = ctx.state.repos.get(repo_root)
    if repo is None:
        return False
    tip = repo.HEAD_hash()
    return tip is not None and tip != "a0a0a0a01"


def _ch7_reject(ctx: EvalContext) -> bool:
    return "rejected" in ctx.last_output.lower()


def _ch7_push(ctx: EvalContext) -> bool:
    repo_root = _infra_repo_root(ctx.state)
    repo = ctx.state.repos.get(repo_root)
    if repo is None:
        return False
    local_tip = repo.HEAD_hash()
    if local_tip is None:
        return False
    remote = ctx.state.server.get(repo.remotes.get("origin", ""))
    return remote.tip("main") == local_tip


CHAPTER = Chapter(
    id="chapter-7",
    index=7,
    title="Working With Remote Repositories",
    story=[
        "You're not the only developer in this company.",
        "The acme-infra project lives on the company's git server and you need it:",
        "",
        "    git@git.acme.dev:acme/acme-infra.git",
        "",
        "Clone that repository, switch into the clone, and push your own work to it.",
        "It's the same workflow as with any shared project: clone, edit, commit,",
        "push.",
    ],
    concept=[
        "A remote repository lives somewhere else — on the company's server.",
        "You don't edit it in place; you work on your own copy and sync with tools:",
        "",
        "  • `git clone <url>` — downloads the whole repo into a new directory.",
        "  • `git remote -v` — shows the remotes configured for this repo",
        "    (`origin` was already configured by the clone).",
        "  • `git push origin <branch>` — uploads your commits to the remote.",
        "  • `git pull origin <branch>` — downloads and merges the remote's commits.",
        "    Under the hood, it's `git fetch` (download) + `git merge` (merge).",
        "  • `git fetch` alone just downloads the new commits without merging.",
        "",
        "A push only succeeds if the remote's tip is an ancestor of your local",
        "branch — i.e. it's a \"fast-forward\". If a coworker pushed a new",
        "commit while you were working, your push will be REJECTED: the remote",
        "isn't an ancestor of yours. Resolve it by running `git pull` (which",
        "fetches and merges), resolving any conflicts, then push again.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch7-clone",
            text="Clone the acme-infra repository at git@git.acme.dev:acme/acme-infra.git.",
            hints=[
                "The repo lives on the company's git server.",
                "Use:  git clone <url>",
                "Run:  git clone git@git.acme.dev:acme/acme-infra.git",
                "Type:  git clone git@git.acme.dev:acme/acme-infra.git",
            ],
            check=_ch7_clone,
            success_text="Cloned into ~/projects/acme-infra. Switch into it.",
        ),
        Objective(
            id="ch7-cd",
            text="cd into the clone so your commands run inside it.",
            hints=[
                "The clone created a new directory — that's where you work from now on.",
                "Run:  cd acme-infra",
                "Run:  cd acme-infra",
                "Type:  cd acme-infra",
            ],
            check=_ch7_cd,
            success_text="Good — you are inside the repo now.",
        ),
        Objective(
            id="ch7-remote",
            text="Inspect the remotes configured for this clone (git remote -v).",
            hints=[
                "Once cloned, a remote named `origin` exists and points back at the server.",
                "Run:  git remote -v",
                "Run:  git remote -v",
                "Type:  git remote -v",
            ],
            check=_ch7_remote,
            success_text="You can see where the code lives on the server.",
        ),
        Objective(
            id="ch7-commit",
            text="Make your own change and commit it inside acme-infra.",
            hints=[
                "Edit the README and commit it.",
                "Run:  echo \"my update\" >> README.md  (then git add ., git commit -m \"my update\")",
                "Type:  echo \"my update\" >> README.md && git add . && git commit -m \"my update\"",
                "Type:  echo \"my update\" >> README.md && git add . && git commit -m \"my update\"",
            ],
            check=_ch7_commit,
            success_text="Committed! Now push it up.",
        ),
        Objective(
            id="ch7-reject",
            text="Push your commit to origin — expect the push to be REJECTED.",
            hints=[
                "Push with:  git push origin main",
                "Push with:  git push origin main",
                "Run:  git push origin main",
                "Type:  git push origin main",
            ],
            check=_ch7_reject,
            success_text="Rejected for a good reason: a coworker pushed an update at roughly the same time.",
        ),
        Objective(
            id="ch7-push",
            text="Pull the remote's changes (fetch + merge), resolve conflicts, and push again.",
            hints=[
                "Fix the rejection:  git pull origin main",
                "Then edit README.md if it shows merge conflicts, `git add`, and `git commit` the result.",
                "Then push again with:  git push origin main",
                "Type:  git pull origin main; fix the conflicts; git push origin main",
            ],
            check=_ch7_push,
            success_text="Push accepted! You are now fully a remote workflow user.",
        ),
    ],
    completion=[
        "Remote workflow mastered. You always get a copy of the repo,",
        "you never push someone else's commits wrongly, and you now know",
        "what `git fetch`, `git pull` and `git remote` mean.",
    ],
)
