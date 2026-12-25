"""Chapter 4: Your Project's History"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath
from gitquest.repository import Commit

_DEFAULT_README = (
    "# acme-webapp\n\n"
    "An in-development web application for the product team.\n"
    "Current development priority: the login flow.\n"
)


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
        hash="a1a1a1a01",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": _DEFAULT_README, "src/main.py": "# acme-webapp services\nprint('hello')\n"},
    )
    repo.commits[base.hash] = base
    repo.branches["main"] = base.hash
    repo.index = dict(base.tree)
    repo.apply_tree(base.tree)


def _ch4_log(ctx: EvalContext) -> bool:
    return ctx.ran_command("git log")


def _ch4_show(ctx: EvalContext) -> bool:
    return ctx.ran_command("git show")


def _ch4_diff(ctx: EvalContext) -> bool:
    return ctx.ran_command("git diff")


CHAPTER = Chapter(
    id="chapter-4",
    index=4,
    title="Your Project's History",
    story=[
        "The project exists in history now. Time to actually look at it.",
        "Git has a few commands that tell you what happened, who did it,",
        "and what changed. That's the whole point of version control.",
    ],
    concept=[
        "`git log` walks the commit graph backwards. Commits are nodes, and",
        "each references its parent, so you can see the history unfold.",
        "",
        "`git show` displays a single commit and its diff.",
        "`git diff` shows you the difference between the filesystem and the repo.",
        "",
        "Small tip: a commit hash is a unique identifier for a snapshot."
        " You'll see your \"Initial commit\" hashed above.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch4-log",
            text="Inspect the commit history with `git log`.",
            hints=[
                "You have history now. Look at it.",
                "Try:  git log",
                "Run:  git log",
                "Type:  git log",
            ],
            check=_ch4_log,
            success_text="History. You have it. Try to keep it accurate.",
        ),
        Objective(
            id="ch4-show",
            text="Show the details of the latest commit.",
            hints=[
                "You have one commit so far.",
                "With no arguments, `git show` shows the HEAD commit.",
                "Run:  git show",
                "Type:  git show",
            ],
            check=_ch4_show,
            success_text="There it is. The author is you. You're the reason that file exists.",
        ),
        Objective(
            id="ch4-diff",
            text="See what's different from your repository (git diff).",
            hints=[
                "Changes vs the last commit are visible with `git diff`.",
                "Right now, with a clean tree, `git diff` is empty.",
                "Add a line to README.md and then run `git diff`.",
                "Type:  git add README.md && git diff",
            ],
            check=_ch4_diff,
            success_text="You can see the difference between the working tree and the repo.",
        ),
    ],
    completion=[
        "You now know how to inspect history. Try not to look at the diff too",
        "closely; it's a lot of history to digest.",
    ],
)
