"""Chapter 3: Saving Your Work"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath


def _setup(state) -> None:
    state.cwd = normpath("/home/" + state.username + "/projects/acme-webapp")
    repo = state.get_repo(state.cwd)
    if not repo.initialized:
        repo.init()


def _default_readme() -> str:
    return "# acme-webapp\n\nAn in-development web application for the product team.\nCurrent development priority: the login flow.\n"


def _ch3_edit(ctx: EvalContext) -> bool:
    content = ctx.state.fs.read_file(
        normpath("/home/" + ctx.state.username + "/projects/acme-webapp/README.md")
    )
    return content != _default_readme() and len(content) > 0


def _ch3_stage_one(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    return repo is not None and "README.md" in repo.index


def _ch3_stage_all(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return "README.md" in repo.index and "src/main.py" in repo.index


def _ch3_commit(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    tip = repo.HEAD_hash()
    return tip is not None and repo.commits[tip].message.strip() != ""


CHAPTER = Chapter(
    id="chapter-3",
    index=3,
    title="Saving Your Work",
    story=[
        "The project has a repository, but nothing has been saved yet.",
        "You're the only dev on this project who needs to stash away a",
        "chaotic work session. Let's get your first real commit in.",
    ],
    concept=[
        "In Git, changes go through a staging area:",
        "",
        "  1. You edit a file (the working directory),",
        "  2. You `git add` it (the staging area / index),",
        "  3. You `git commit` it (a snapshot in history).",
        "",
        "Commits are snapshots of the project. They're how you go back",
        "to working states and tell other people what changed.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch3-edit",
            text="Edit the README.md file (write a line about the login work).",
            hints=[
                "Change some content in the project first.",
                "You can append a line with: echo \"my line\" >> README.md",
                "Add a line to README.md:  echo \"login in progress\" >> README.md",
                "Type:  echo \"login in progress\" >> README.md",
            ],
            check=_ch3_edit,
            success_text="Noted in the file. Nothing saved yet, though.",
        ),
        Objective(
            id="ch3-stage",
            text="Stage the README.md file.",
            hints=[
                "Staged files go in Git's \"index\".",
                "Use `git add` with the file name.",
                "Run:  git add README.md",
                "Type:  git add README.md",
            ],
            check=_ch3_stage_one,
            success_text="Staged. Now it's about to become part of history.",
        ),
        Objective(
            id="ch3-stage-all",
            text="Stage ALL files in the project.",
            hints=[
                "There's a nicer way to stage everything at once.",
                "Try `git add .` to stage everything in this directory.",
                "Run:  git add .",
                "Type:  git add .",
            ],
            check=_ch3_stage_all,
            success_text="Everything's staged. Almost there.",
        ),
        Objective(
            id="ch3-commit",
            text="Create a commit with a message.",
            hints=[
                "Staged changes become a snapshot with a commit.",
                "Use `git commit -m \"your message\"`.",
                "Run:  git commit -m \"Initial commit\"",
                "Type:  git commit -m \"Initial commit\"",
            ],
            check=_ch3_commit,
            success_text="Congratulations! You committed. That's a snapshot of your project. Try not to get emotional.",
        ),
    ],
    completion=[
        "You just saved your work the Git way. Nice.",
        "Next up: actually look at your history.",
    ],
)
