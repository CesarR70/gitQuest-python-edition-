"""Chapter 2: Your First Repository"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath


def _setup(state) -> None:
    state.cwd = normpath("/home/" + state.username + "/projects/acme-webapp")


def _ch2_init(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    return repo is not None and repo.initialized


def _ch2_status(ctx: EvalContext) -> bool:
    return ctx.ran_command("git status") and "No commits" in ctx.last_output or ctx.ran_command("git status")


CHAPTER = Chapter(
    id="chapter-2",
    index=2,
    title="Your First Repository",
    story=[
        "The project has no version control yet. It's like a diary for code that",
        "doesn't exist yet. Spoiler alert: that's about to change.",
        "",
        "Let's initialize a Git repository so this project has a history.",
    ],
    concept=[
        "`git init` is Git's generating key. It creates the `.git` directory,",
        "which quietly stores the project's history next to your files.",
        "",
        "Once the repo exists, `git status` tells you where everything stands:",
        "what's being tracked, what's not, and what has changed.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch2-init",
            text="Initialize a Git repository in the project directory.",
            hints=[
                "Git has a command to make a new repo from scratch.",
                "Look at starting with `git init`.",
                "Start a new repository with:  git init",
                "Type:  git init",
            ],
            check=_ch2_init,
            success_text="The `.git` directory now lives in this project. It doesn't hold anything interesting yet.",
        ),
        Objective(
            id="ch2-status",
            text="Check the status of the empty repository.",
            hints=[
                "Git has a way to tell you the state of a repository.",
                "Try `git status` to find out what Git currently tracks.",
                "Run:  git status",
                "Type:  git status",
            ],
            check=_ch2_status,
            success_text="Everything is untracked. Git doesn't know anything yet. That's fine.",
        ),
    ],
    completion=[
        "Now the project has a memory. You just created it, and you did it",
        "without telling anyone. Nice work.",
        "",
        "Next up: actually saving you changes, because right now nothing is kept.",
    ],
)
