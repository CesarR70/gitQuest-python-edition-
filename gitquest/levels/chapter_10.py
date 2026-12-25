"""Chapter 10: You're Almost a Developer Now"""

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
        hash="e00100000",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-webapp\nDevelopment project.\n", "src/main.py": "# acme-webapp services\nprint('initial')\n"},
    )
    repo.commits[base.hash] = base
    repo.branches["main"] = base.hash
    repo.index = dict(base.tree)
    repo.apply_tree(base.tree)

    # An upstream commit exists on the remote.
    url = "git@git.acme.dev:acme/acme-webapp.git"
    remote = state.server.get(url)
    remote_commit = Commit(
        hash="e00200000",
        message="chore: update the README",
        author="coworker",
        timestamp="Mon Jan 15 09:30:00 2024 +0000",
        parents=[base.hash],
        tree={"README.md": "# acme-webapp\nDevelopment project VERSION 2.0.\n", "src/main.py": "# acme-webapp services\nprint('initial')\n"},
    )
    remote.commits[remote_commit.hash] = remote_commit
    remote.branches["main"] = remote_commit.hash
    repo.add_remote("origin", url)


def _ch10_status(ctx: EvalContext) -> bool:
    return ctx.ran_command("git status")


def _ch10_branch(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return repo.current_branch() == "feature/update"


def _ch10_commit(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    tip = repo.HEAD_hash()
    return tip is not None and tip != "e00100000"


def _ch10_pull(ctx: EvalContext) -> bool:
    return ctx.ran_command("git pull")


def _ch10_resolve(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    tip = repo.HEAD_hash()
    if tip is None:
        return False
    commit = repo.commits[tip]
    # the merge commit from the pull exists
    return len(commit.parents) >= 2


def _ch10_push(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    local_tip = repo.HEAD_hash()
    if local_tip is None:
        return False
    remote = ctx.state.server.get(repo.remotes.get("origin", ""))
    return remote.tip("main") == local_tip or remote.tip("feature/update") == local_tip


CHAPTER = Chapter(
    id="chapter-10",
    index=10,
    title="You're Almost a Developer Now",
    story=[
        "Time to apply everything you've learned in a realistic scenario.",
        "The feature request: rewrite the README.",
        "",
        "Step 1: inspect the repository state.",
        "Step 2: make a feature branch.",
        "Step 3: commit the change.",
        "Step 4: pull the latest upstream changes.",
        "Step 5: resolve the conflicts.",
        "Step 6: push it all.",
    ],
    concept=[
        "All the concepts you learned — stage, commit, branch, merge,",
        "pull, and push — are lined up here. Take a breath and don't",
        "skip ahead.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch10-status",
            text="Inspect the repository state.",
            hints=[
                "Start with the same check every project gets.",
                "Run:  git status",
                "Run:  git status",
                "Type:  git status",
            ],
            check=_ch10_status,
            success_text="You're doing it right.",
        ),
        Objective(
            id="ch10-branch",
            text="Create a feature branch called feature/update.",
            hints=[
                "You need an isolated branch for the work.",
                "Run:  git switch -c feature/update",
                "Run:  git switch -c feature/update",
                "Type:  git switch -c feature/update",
            ],
            check=_ch10_branch,
            success_text="Branch created. Nice and clean.",
        ),
        Objective(
            id="ch10-commit",
            text="Edit README.md, stage, and commit the change (with a message).",
            hints=[
                "Edit the README. Stage and commit.",
                "Edit: echo \"feature/update in progress\" >> README.md",
                "Run:  git add .  then  git commit -m \"Update README\"",
                "Type:  git add .  then  git commit -m \"Update README\"",
            ],
            check=_ch10_commit,
            success_text="Committed. Make sure it's the right branch.",
        ),
        Objective(
            id="ch10-pull",
            text="Pull the latest upstream changes (git pull).",
            hints=[
                "The upstream branch has new commits you don't have.",
                "Run:  git pull origin main",
                "Run:  git pull origin main",
                "Type:  git pull origin main",
            ],
            check=_ch10_pull,
            success_text="An update happened. Let's see it.",
        ),
        Objective(
            id="ch10-resolve",
            text="Resolve the conflict and commit the result.",
            hints=[
                "Both updates touched the README. Edit the file to merge them.",
                "Edit README.md, then git add README.md, then commit.",
                "Type:  git add README.md  then  git commit -m \"Merge upstream changes\"",
                "Type:  git add README.md  then  git commit -m \"Merge upstream changes\"",
            ],
            check=_ch10_resolve,
            success_text="That's a merge commit. You're doing the hard half of the job.",
        ),
        Objective(
            id="ch10-push",
            text="Push your finished work to the remote repository.",
            hints=[
                "Finish by pushing. Run:  git push origin feature/update",
                "Run:  git push origin feature/update",
                "Type:  git push origin feature/update",
                "Type:  git push origin feature/update",
            ],
            check=_ch10_push,
            success_text="Pushed! You might actually pass your performance review.",
        ),
    ],
    completion=[
        "Congratulations! You made it through.",
        "This is the hard part of the job: actually committing your work.",
        "",
        "Your resume said you were Git-fluent.",
        "This year's review is finally going to be honest.",
    ],
)
