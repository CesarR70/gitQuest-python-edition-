"""Chapter 5: Working With Branches"""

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
        hash="a1a1a1a01",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-webapp\n\nAn in-development web application for the product team.\n"},
    )
    repo.commits[base.hash] = base
    repo.branches["main"] = base.hash
    repo.index = dict(base.tree)
    repo.apply_tree(base.tree)


def _ch5_branch(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    return repo is not None and repo.current_branch() == "feature/login"


def _ch5_edit_commit(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    tip = repo.HEAD_hash()
    if tip is None:
        return False
    main_tip = repo.branches.get("main")
    return tip != main_tip and repo.commits[tip].message.strip() != ""


def _ch5_switch(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    return repo is not None and repo.current_branch() == "main"


def _ch5_clean_main(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    main_tip = repo.branches.get("main")
    if main_tip is None:
        return False
    return repo.commits[main_tip].tree.get("README.md", "") == "# acme-webapp\n\nAn in-development web application for the product team.\n"


CHAPTER = Chapter(
    id="chapter-5",
    index=5,
    title="Working With Branches",
    story=[
        "You want to add the login flow to this project, but messing with `main`",
        "without a proper branch would be sloppy, I mean it.",
        "",
        "Let's make a branch for the login work.",
    ],
    concept=[
        "A branch in Git is a separate line of development. It's a pointer to",
        "one commit, and you can have as many as you want.",
        "",
        "`git switch` moves you between branches. `git checkout -b` and",
        "`git switch -c` create a new branch and switch to it in one go.",
        "",
        "`main` is the line everyone is watching. If you commit there",
        "without a branch, it's chaos.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch5-branch",
            text="Create and switch to a feature branch called feature/login.",
            hints=[
                "You need a branch for the login work.",
                "Both `git switch -c` and `git checkout -b` create a branch.",
                "Run:  git switch -c feature/login",
                "Type:  git switch -c feature/login",
            ],
            check=_ch5_branch,
            success_text="Branch created. The login work now has its own line of development.",
        ),
        Objective(
            id="ch5-commit",
            text="Make a change on the feature branch and commit it.",
            hints=[
                "Edit a file and commit the change on the branch.",
                "Edit README.md, stage it, commit: echo \"login work\" >> README.md && git add README.md && git commit -m \"WIP login\"",
                "Run:  echo \"login work\" >> README.md  then  git add README.md  then  git commit -m \"WIP login\"",
                "Type:  echo \"login work\" >> README.md  then  git add README.md  then  git commit -m \"WIP login\"",
            ],
            check=_ch5_edit_commit,
            success_text="Login work committed on the feature branch. main is untouched.",
        ),
        Objective(
            id="ch5-switch",
            text="Switch back to main.",
            hints=[
                "You're done on the feature branch for now; make sure you're on main.",
                "Use `git switch` (or checkout) to get back to main.",
                "Run:  git switch main",
                "Type:  git switch main",
            ],
            check=_ch5_switch,
            success_text="Back on main. Let's verify that your login work is not there.",
        ),
        Objective(
            id="ch5-clean",
            text="Verify that main's README.md is unchanged.",
            hints=[
                "Check the README content on main.",
                "Use `cat` to read the file.",
                "Run:  cat README.md",
                "Type:  cat README.md",
            ],
            check=_ch5_clean_main,
            success_text="Clean. That's what branches are for.",
        ),
    ],
    completion=[
        "You made a branch, committed on it, and switched back without",
        "breaking main. I'm going to pretend I didn't notice this looks",
        "a little bit organized.",
    ],
)
