"""Chapter 6: Bringing Changes Together"""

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
    main_base = Commit(
        hash="b00100000",
        message="Initial commit",
        author=state.username,
        timestamp="Mon Jan 15 09:00:00 2024 +0000",
        parents=[],
        tree={"README.md": "# acme-webapp\n\nfirst paragraph\n"},
    )
    repo.commits[main_base.hash] = main_base
    repo.branches["main"] = main_base.hash
    repo.index = dict(main_base.tree)
    repo.apply_tree(main_base.tree)
    # Feature branch with an extra commit (same file, different content).
    repo.branches["feature/login"] = main_base.hash
    feature_tree = {"README.md": "# acme-webapp\n\nfeature branch content\n"}
    feature_commit = Commit(
        hash="b00200000",
        message="feat: login branch work",
        author=state.username,
        timestamp="Mon Jan 15 09:10:00 2024 +0000",
        parents=[main_base.hash],
        tree=feature_tree,
    )
    repo.commits[feature_commit.hash] = feature_commit
    repo.branches["feature/login"] = feature_commit.hash
    # Main also gets a new commit (simulating your teammate's update).
    main_tree = {"README.md": "# acme-webapp\n\nmain branch content\n"}
    main_commit = Commit(
        hash="b00300000",
        message="chore: update readme on main",
        author="coworker",
        timestamp="Mon Jan 15 09:15:00 2024 +0000",
        parents=[main_base.hash],
        tree=main_tree,
    )
    repo.commits[main_commit.hash] = main_commit
    repo.branches["main"] = main_commit.hash
    repo.index = dict(main_tree)
    repo.apply_tree(main_tree)


def _ch6_merge(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return repo.conflict is not None or ctx.ran_command("git merge")


def _ch6_conflict_seen(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    return repo.conflict is not None


def _ch6_resolve(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    if repo is None:
        return False
    if repo.conflict is not None:
        return False
    tip = repo.HEAD_hash()
    if tip is None:
        return False
    commit = repo.commits[tip]
    return len(commit.parents) == 2


CHAPTER = Chapter(
    id="chapter-6",
    index=6,
    title="Bringing Changes Together",
    story=[
        "Your teammate edited README.md on `main` while you were working on",
        "your feature/login branch. Both of you changed the same file.",
        "",
        "Time to bring the branches together. When Git merges branches that",
        "both edited the same file, it can't guess what the result should be —",
        "that's where you come in.",
    ],
    concept=[
        "About to go wrong. Both branches changed README.md, so the merge",
        "will STOP with a conflict. Git writes both sides into the file with",
        "markers:   <<<<<<< HEAD   (your main's version)",
        "           =======   (a divider)",
        "           >>>>>>> feature/login   (your branch's version)",
        "",
        "The file as Git leaves it behind is NOT finished. You must:",
        "  1. edit README.md — remove the markers and keep the lines that",
        "     should survive, so the resolved file takes the good parts of BOTH",
        "     branches,",
        "  2. git add README.md,",
        "  3. git commit — that final commit closes the merge.",
        "",
        "If you skip this, the conflict stays on disk and every later merge or",
        "rebase burns time re-working the same broken file. Resolving it by",
        "hand is not optional — it IS the merge.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch6-merge",
            text="Merge feature/login into main.",
            hints=[
                "You have a feature branch that needs to come home.",
                "Use `git merge` with the branch name.",
                "Run:  git merge feature/login",
                "Type:  git merge feature/login",
            ],
            check=_ch6_merge,
            success_text="Something happened. That's the conflict — the point of the exercise.",
        ),
        Objective(
            id="ch6-conflict",
            text="Look at the conflict markers in README.md (<<<<<<<, =======, >>>>>>>).",
            hints=[
                "The merge message told you exactly which file to look at.",
                "Both sides edited the same file. Check `git status` — it lists README.md as unmerged.",
                "Run:  cat README.md",
                "Type:  cat README.md",
            ],
            check=_ch6_conflict_seen,
            success_text="Both sides' changes are sitting in README.md. Now fix it.",
        ),
        Objective(
            id="ch6-resolve",
            text="Edit README.md to remove the markers and keep both sides' changes, then `git add` and `git commit`.",
            hints=[
                "Remove the markers by hand-editing README.md.",
                "The resolved README.md must contain: the main-side line AND the feature-side line.",
                "Run:  echo \"# acme-webapp\\n\\nboth changes kept\\n\" > README.md  then  git add README.md  then  git commit -m \"Merge branch feature/login\"",
                "Type:  echo \"# acme-webapp\\n\\nboth changes kept\\n\" > README.md  then  git add README.md  then  git commit -m \"Merge branch feature/login\"",
            ],
            check=_ch6_resolve,
            success_text="That's the merge. The conflict is resolved because you edited the file — because the file matters.",
        ),
    ],
    completion=[
        "Merge done! You fixed a merge conflict by hand, which is exactly",
        "what every real merge-conflict specialist does.",
        "Next: the remote repository.",
    ],
)
