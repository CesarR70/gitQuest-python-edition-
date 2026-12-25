"""Chapter 8: When Things Go Wrong"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath
from gitquest.repository import Commit


def _setup(state) -> None:
    state.cwd = normpath("/home/" + state.username + "/projects/acme-webapp")
    repo = state.get_repo(state.cwd)
    if not repo.initialized:
        repo.init()
    repo.commits = {}
    repo.branches = {}
    repo.head = "main"
    repo.index = {}
    base = Commit(
        hash="c00100000",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={
            "README.md": "# acme-webapp\nstable version\n",
            "notes.txt": "stable notes\n",
        },
    )
    repo.commits[base.hash] = base
    repo.branches["main"] = base.hash
    repo.index = dict(base.tree)
    repo.apply_tree(base.tree)
    # A stray, accidental edit in the working tree.
    README = normpath("/home/" + state.username + "/projects/acme-webapp/README.md")
    state.fs.write_file(README, "# acme-webapp\nBROKEN EDIT\n")


def _default_readme() -> str:
    return "# acme-webapp\nstable version\n"


def _ch8_restore(ctx: EvalContext) -> bool:
    content = ctx.state.fs.read_file(
        normpath("/home/" + ctx.state.username + "/projects/acme-webapp/README.md")
    )
    return content == _default_readme()


def _ch8_unstage(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return "README.md" not in repo.index


def _ch8_stash(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    return repo is not None and len(repo.stashes) >= 1


def _ch8_revert(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return any(c.message.startswith("Revert") for c in repo.commits.values())


CHAPTER = Chapter(
    id="chapter-8",
    index=8,
    title="When Things Go Wrong",
    story=[
        "Time for the inevitable accidents.",
        "You edited the wrong line. Your notes are in state X but the file",
        "is in state Y. Have no fear: Git is quite good at fixing this.",
    ],
    concept=[
        "Git has tools for backing out of work:",
        "",
        "  • `git restore` — throws away changes to a single file",
        "  • `git reset --hard` — discards everything",
        "  • `git stash` — parks unfinished work and resets the working tree",
        "  • `git revert` — creates a new commit that undoes a commit",
        "",
        "Understand the difference: restore/reset/stash are destructive",
        "to the working tree but safe for history. `git revert` is a new",
        "commit, so history stays intact.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch8-restore",
            text="Discard the accidental change in README.md (git restore).",
            hints=[
                "Something went wrong with the file. Throw that mistake away.",
                "Try:  git restore README.md",
                "Run:  git restore README.md",
                "Type:  git restore README.md",
            ],
            check=_ch8_restore,
            success_text="Restored the README to the last committed state. Easy.",
        ),
        Objective(
            id="ch8-unstage",
            text="Stage a file and then unstage it (git restore --staged).",
            hints=[
                "Stage something back. Then throw it out.",
                "Stage it, then run:  git restore --staged README.md",
                "Run:  git add README.md  then  git restore --staged README.md",
                "Type:  git restore --staged README.md",
            ],
            check=_ch8_unstage,
            success_text="Unstaged. The file is back to being untracked.",
        ),
        Objective(
            id="ch8-stash",
            text="Park unfinished work with git stash.",
            hints=[
                "Keep ideas fresh by stashing them away.",
                "Stage an edit, then run:  git stash",
                "Run:  git add notes.txt  then  git stash",
                "Type:  git stash",
            ],
            check=_ch8_stash,
            success_text="Stashed! Your work for later is saved until you ask for it back.",
        ),
        Objective(
            id="ch8-revert",
            text="Revert any bad commit you've made (git revert <hash>).",
            hints=[
                "Bad commit gone wrong? `git revert` produces a commit that undoes it.",
                "Find the bad commit with `git log` and reverse it.",
                "Run:  git log --oneline  then  git revert <hash>",
                "Type:  git revert <hash>",
            ],
            check=_ch8_revert,
            success_text="Reverted. History preserved; your mistake erased.",
        ),
    ],
    completion=[
        "Recoveries: now under your control.",
        "Next: you'll meet the team that made your work possible.",
    ],
)
