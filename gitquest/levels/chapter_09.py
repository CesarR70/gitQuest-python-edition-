"""Chapter 9: Working With Other Developers"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath
from gitquest.repository import Commit

_README_BASE = "# acme-webapp\nmain branch contents\n"


def _setup(state) -> None:
    state.cwd = normpath("/home/" + state.username + "/projects/acme-webapp")
    repo = state.get_repo(state.cwd)
    if not repo.initialized:
        repo.init()
    repo.commits = {}
    repo.branches = {}
    repo.head = "feature/login"
    repo.index = {}

    base = Commit(
        hash="d00100000",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-webapp\nmain branch contents\n"},
    )
    repo.commits[base.hash] = base
    repo.branches["main"] = base.hash
    repo.branches["feature/login"] = base.hash
    repo.head = "feature/login"

    # Feature branch commits: we add a "login" line on the feature side.
    feature_tree = {"README.md": "# acme-webapp\nmain branch contents\nlogin in progress\n"}
    feature_commit = Commit(
        hash="d00200000",
        message="feat: login in progress",
        author=state.username,
        timestamp="Mon Jan 15 09:10:00 2024 +0000",
        parents=[base.hash],
        tree=feature_tree,
    )
    repo.commits[feature_commit.hash] = feature_commit
    repo.branches["feature/login"] = feature_commit.hash

    # Main changes the same line on main.
    main_tree = {"README.md": "# acme-webapp\nmain updated this line\n"}
    main_commit = Commit(
        hash="d00300000",
        message="chore: main branch update",
        author="coworker",
        timestamp="Mon Jan 15 09:15:00 2024 +0000",
        parents=[base.hash],
        tree=main_tree,
    )
    repo.commits[main_commit.hash] = main_commit
    repo.branches["main"] = main_commit.hash
    repo.index = dict(feature_tree)
    repo.apply_tree(feature_tree)

    # A small remote exists too, so chapter-9 navigation has a fetch to do.
    url = "git@git.acme.dev:acme/acme-webapp.git"
    remote = state.server.get(url)
    base_remote = Commit(
        hash="d00400000",
        message="Initial commit on origin",
        author="boss",
        timestamp="Mon Jan 15 08:59:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-webapp\nfrom the remote\n"},
    )
    remote.commits[base_remote.hash] = base_remote
    remote.branches["main"] = base_remote.hash
    repo.add_remote("origin", url)


def _ch9_fetch(ctx: EvalContext) -> bool:
    return ctx.ran_command("git fetch")


def _ch9_rebase(ctx: EvalContext) -> bool:
    return ctx.ran_command("git rebase")


def _ch9_rebase_continue(ctx: EvalContext) -> bool:
    return ctx.ran_command("git rebase --continue")


def _ch9_cherry_pick(ctx: EvalContext) -> bool:
    return ctx.ran_command("git cherry-pick")


CHAPTER = Chapter(
    id="chapter-9",
    index=9,
    title="Working With Other Developers",
    story=[
        "You're not alone on this project.",
        "There's another commit waiting on the remote that you want in",
        "your branch. Time to fetch and rebase.",
    ],
    concept=[
        "Branches let you parallelize work, but eventually you want to",
        "bring it all together. `git rebase` replays your commits onto the",
        "latest main instead of merging them in. It keeps history linear:",
        "",
        "  1. Fetch the latest commits (`git fetch`),",
        "  2. Rebase onto the target branch (`git rebase main`),",
        "  3. If there's a conflict, resolve it and `git rebase --continue`.",
        "",
        "`git cherry-pick` lets you take one specific commit onto another",
        "branch — nice for applying a single fix.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch9-fetch",
            text="Fetch the latest commits from the remote.",
            hints=[
                "There's a repo you should sync up with.",
                "Run:  git fetch origin",
                "Run:  git fetch origin",
                "Type:  git fetch origin",
            ],
            check=_ch9_fetch,
            success_text="Remote state synced.",
        ),
        Objective(
            id="ch9-rebase",
            text="Rebase your feature branch onto main.",
            hints=[
                "Your feature branch has commits carrying on top of main.",
                "Run:  git rebase main",
                "Run:  git rebase main",
                "Type:  git rebase main",
            ],
            check=_ch9_rebase,
            success_text="Something happened. Let's check.",
        ),
        Objective(
            id="ch9-rebase-resolve",
            text="Resolve the rebase conflict.",
            hints=[
                "Both sides changed README.md. Resolve it by editing the file.",
                "Fix conflicts manually, then stage and run:  git rebase --continue",
                "Type:  git rebase --continue",
                "Type:  git rebase --continue",
            ],
            check=_ch9_rebase_continue,
            success_text="Rebased! History is linear again.",
        ),
        Objective(
            id="ch9-cherry-pick",
            text="Cherry-pick the login commit onto main.",
            hints=[
                "You still want to promote the login work to main.",
                "Switch to main:  git switch main",
                "Then run:  git cherry-pick <hash>",
                "Type:  git switch main  then  git cherry-pick <hash>",
            ],
            check=_ch9_cherry_pick,
            success_text="The login commit is now on main. Ship it.",
        ),
    ],
    completion=[
        "You've survived the week. Branching, rebasing, cherry-picking...",
        "Amazing!",
    ],
)
