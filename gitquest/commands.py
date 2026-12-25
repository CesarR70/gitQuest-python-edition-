"""Command parser + dispatcher for the simulated workstation.

Handles `git ...` commands and a small shell-like set of commands. All
output is returned as text; the caller prints it.
"""

from __future__ import annotations

import shlex
from typing import List, Optional, Tuple

from .repository import Commit, Repository
from .state import GameState
from .filesystem import normpath


class CommandFailure(Exception):
    def __init__(self, output: str):
        super().__init__(output)
        self.output = output


def parse(line: str) -> Tuple[Optional[List[str]], Optional[str]]:
    line = line.strip()
    if not line:
        return None, None
    try:
        argv = shlex.split(line)
    except ValueError as e:
        return None, f"bash: line 1: {e}\n"
    if not argv:
        return None, None
    return argv, None


def _repo_or_fail(state: GameState) -> Repository:
    repo = state.repo_at()
    if repo is None:
        raise CommandFailure("fatal: not a git repository (or any of the parent directories): .git\n")
    return repo


def _get_repo_index_paths(repo: Repository, rel_paths: List[str]) -> List[str]:
    """Return (resolved rel paths). Missing paths are handled by caller."""
    out = []
    for rel in rel_paths:
        if rel == ".":
            out.append(".")
            continue
        out.append(rel.lstrip("/"))
    return out


# ---------------------------------------------------------------------------
# Git commands
# ---------------------------------------------------------------------------

def _cmd_git(state: GameState, argv: List[str]) -> str:
    if len(argv) < 2:
        return ("usage: git [--version] [-C <path>] <command> [<args>]\n\n"
                "Most git commands are supported by gitQuest.\n"
                "Type `help` for game commands or `hint` for next steps.\n")

    sub = argv[1]
    args = argv[2:]

    if sub == "init":
        repo = state.repo_at()
        if repo is not None and repo.initialized:
            # re-init on the same directory is fine and idempotent
            return "Reinitialized existing Git repository in " + repo.root + "/.git/\n"
        repo = state.get_repo(state.cwd)
        repo.init()
        return "Initialized empty Git repository in " + repo.root + "/.git/\n"

    if sub == "clone":
        return _clone(state, args)

    if sub == "--help" or sub == "help":
        return "git quick help:\n" + (
            "  init, add, commit, status, log, show, diff, branch, switch, checkout,\n"
            "  merge, remote, clone, fetch, pull, push, restore, reset, revert,\n"
            "  stash, rebase, cherry-pick\n")

    if sub == "--version":
        return "git version 2.54.0 (gitQuest simulation)\n"

    repo = _repo_or_fail(state)

    if sub == "status":
        return _status(repo)
    if sub == "add":
        return _add(repo, args)
    if sub == "commit":
        return _commit(repo, args)
    if sub == "log":
        return _log(repo, args)
    if sub == "show":
        return _show(repo, args)
    if sub == "diff":
        return _diff(repo, args)
    if sub == "branch":
        return _branch(repo, args)
    if sub == "switch":
        return _switch(repo, args)
    if sub == "checkout":
        return _checkout(repo, args)
    if sub == "switch-detach":
        pass
    if sub == "merge":
        return _merge(repo, args)
    if sub == "remote":
        return _remote(repo, args, state)
    if sub == "fetch":
        return _fetch(state, repo, args)
    if sub == "pull":
        return _pull(state, repo, args)
    if sub == "push":
        return _push(state, repo, args)
    if sub == "restore":
        return _restore(repo, args)
    if sub == "reset":
        return _reset(repo, args)
    if sub == "revert":
        return _revert(repo, args)
    if sub == "stash":
        return _stash(repo, args)
    if sub == "rebase":
        return _rebase(state, repo, args)
    if sub == "cherry-pick":
        return _cherry_pick(state, repo, args)
    if sub.startswith("-"):
        return f"git: unknown option: {sub}\n"
    return f"git: '{sub}' is not a git command. See 'git --help'.\n"


def _status(repo: Repository) -> str:
    head_tip = repo.HEAD_hash()
    branch = repo.current_branch()
    lines = [f"On branch {branch}"]
    if repo.detached():
        lines.insert(1, f"HEAD detached at {repo.head[:7]}")
    lines.append("")
    if not head_tip:
        lines.append("No commits yet")
        lines.append("")
    # conflict state
    if repo.conflict:
        conflict = repo.conflict
        lines.append("Unmerged paths:")
        for rel in conflict.files:
            lines.append(f"  (use \"git add <file>...\" to mark resolved)")
            lines.append(f"        {rel}")
        lines.append("")
    # staged changes
    staged = repo.staged_diff()
    if staged:
        lines.append("Changes to be committed:")
        for rel, content in sorted(staged.items()):
            staged_line = f"\tmodified:   {rel}" if repo.head_tree().get(rel) else f"\tnew file:   {rel}"
            if repo.head_tree().get(rel) == "":
                staged_line = f"\tdeleted:    {rel}"
            lines.append(staged_line)
        lines.append("")
    # unstaged changes
    unstaged = repo.modified_files()
    if unstaged:
        lines.append("Changes not staged for commit:")
        for rel in sorted(unstaged):
            content = unstaged[rel]
            if repo.head_tree().get(rel) == "" or rel not in repo.head_tree():
                lines.append(f"\tnew file:   {rel}")
            elif content is None or content == "":
                lines.append(f"\tdeleted:    {rel}")
            else:
                lines.append(f"\tmodified:   {rel}")
        lines.append("")
    # untracked files
    untracked = repo.untracked_files()
    if untracked:
        lines.append("Untracked files:")
        lines.append("  (use \"git add <file>...\" to include in what will be committed)")
        for rel in untracked:
            lines.append(f"        {rel}")
        lines.append("")
    if not lines:
        return "On branch main\nno changes added to commit\n"
    return "\n".join(lines) + "\n"


def _add(repo: Repository, args: List[str]) -> str:
    if not repo.initialized:
        raise CommandFailure("fatal: not initialized\n")
    if not args:
        # git add with no args stages everything (tracked and untracked)
        work = repo.working_tree_files()
        repo.add(sorted(work.keys()))
        return ""
    paths = [a.lstrip("/") for a in args]
    if not paths and not args:
        pass
    missing = repo.add(paths)
    if missing:
        return f"fatal: pathspec '{missing[0]}' did not match any files\n"
    return ""


def _commit(repo: Repository, args: List[str]) -> str:
    if not repo.initialized:
        raise CommandFailure("fatal: not initialized\n")
    message = None
    if "-m" in args:
        idx = args.index("-m")
        if idx + 1 < len(args):
            message = args[idx + 1]
        else:
            raise CommandFailure("fatal: empty string for -m option\n")
    elif "--message" in args:
        idx = args.index("--message")
        if idx + 1 < len(args):
            message = args[idx + 1]
        else:
            raise CommandFailure("fatal: empty string for --message option\n")
    else:
        # No message -> mimic an editor: abort with a hint.
        return ("# This is a simulated commit message editor.\n"
                "# Please write a message with -m \"your message\" instead.\n"
                "fatal: commit aborted with no message\n")
    if message is None:
        return "fatal: commit aborted: no message given\n"
    staged = repo.staged_diff()
    if not staged:
        return ("On branch " + repo.current_branch() + "\nnothing to commit, working tree clean\n")
    # Finish a pending merge/rebase conflict?
    if repo.conflict and repo.conflict.operation == "merge":
        commit = repo.complete_merge(message)
        if commit is None:
            return "fatal: conflict with merge conflict markers (git add to resolve, then commit)\n"
        return f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n"
    commit = repo.commit(message)
    return (f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n")


def _log(repo: Repository, args: List[str]) -> str:
    oneline = "--oneline" in args
    first_parent = "--first-parent" in args
    tip = repo.HEAD_hash()
    if tip is None:
        return "fatal: No commits yet\n"

    def walk(start: str):
        seen = set()
        stack = [start]
        found = []
        while stack:
            h = stack.pop()
            if h in seen:
                continue
            seen.add(h)
            found.append(h)
            for p in repo.commits[h].parents:
                stack.append(p)
        return found

    out = []
    for h in walk(tip):
        c = repo.commits[h]
        if oneline:
            out.append(f"{c.hash[:7]} {c.message}")
        else:
            out.append(f"commit {c.hash}")
            out.append(f"Author: {c.author} <{c.author}@company.dev>")
            out.append(f"Date:   {c.timestamp}")
            out.append("")
            out.append(f"    {c.message}")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def _show(repo: Repository, args: List[str]) -> str:
    if not args:
        tip = repo.HEAD_hash()
        if tip is None:
            return "fatal: No commits yet\n"
        c = repo.commits[tip]
        lines = [f"commit {c.hash}",
                 f"Author: {c.author} <{c.author}@company.dev>",
                 f"Date:   {c.timestamp}", "",
                 f"    {c.message}", ""]
        if c.parents:
            parent = repo.commits[c.parents[0]]
            if c.parents and c.hash != tip:
                pass
            diff = {}
            for rel in sorted(set(c.tree) | set(parent.tree)):
                if c.tree.get(rel) != parent.tree.get(rel):
                    diff[rel] = (parent.tree.get(rel, ""), c.tree.get(rel, ""))
            if diff:
                lines.append("diff --git")
                for rel, (old, new) in diff.items():
                    lines.append(f"diff --git a/{rel} b/{rel}")
                    lines.append(f"--- a/{rel}")
                    lines.append(f"+++ b/{rel}")
                    if old:
                        lines.append("-" + old)
                    if new:
                        lines.append("+" + new)
        return "\n".join(lines) + "\n"
    hash_prefix = args[0]
    match = [h for h in repo.commits if h.startswith(hash_prefix)]
    if not match:
        return f"fatal: '{hash_prefix}' could not be found\n"
    c = repo.commits[match[0]]
    lines = [f"commit {c.hash}",
             f"Author: {c.author} <{c.author}@company.dev>",
             f"Date:   {c.timestamp}", "",
             f"    {c.message}"]
    return "\n".join(lines) + "\n"


def _diff(repo: Repository, args: List[str]) -> str:
    cached = "--cached" in args or "--staged" in args
    if cached:
        tip = repo.HEAD_hash()
        base = repo.commits[tip].tree if tip else {}
        lines = []
        for rel in sorted(set(repo.index) | set(base)):
            a, b = base.get(rel, ""), repo.index.get(rel, "REMOVED")
            if a == b:
                continue
            lines.append(f"diff --git a/{rel} b/{rel}")
            lines.append(f"--- a/{rel}")
            lines.append(f"+++ b/{rel}")
            lines.append("")
            if a:
                lines.append("-" + a)
            if b != "REMOVED" and b != "":
                lines.append("+" + b)
        if not lines:
            return ""
        return "\n".join(lines) + "\n"
    # working tree vs index
    work = repo.working_tree_files()
    lines = []
    for rel in sorted(set(work) | set(repo.index)):
        a, b = repo.index.get(rel, ""), work.get(rel, None)
        if a == b:
            continue
        lines.append(f"diff --git a/{rel} b/{rel}")
        lines.append(f"--- a/{rel}")
        lines.append(f"+++ b/{rel}")
        lines.append("")
        if a:
            lines.append("-" + a)
        if b:
            lines.append("+" + b)
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def _branch(repo: Repository, args: List[str]) -> str:
    name_arg = next((a for a in args if not a.startswith("-")), None)
    head_branch = repo.current_branch()
    if name_arg and name_arg not in repo.branches:
        # git branch <name> creates a branch
        if repo.HEAD_hash() is None:
            raise CommandFailure("fatal: a branch cannot be created from nothing\n")
        try:
            repo.create_branch(name_arg)
        except RuntimeError:
            return f"fatal: a branch named '{name_arg}' already exists\n"
        return ""
    # list branches
    if args and args[0] == "-d":
        if len(args) < 2:
            return "fatal: branch name expected\n"
        name = args[1]
        if name == head_branch:
            return f"error: cannot delete branch '{name}' checked out at\n"
        if name not in repo.branches:
            return f"error: branch '{name}' not found\n"
        del repo.branches[name]
        return ""
    out = []
    for name, tip in sorted(repo.branches.items()):
        marker = "*" if name == head_branch and not repo.detached() else " "
        out.append(f"{marker} {name}")
    if not out:
        return ""
    return "\n".join(out) + "\n"


def _switch(repo: Repository, args: List[str]) -> str:
    if "-c" in args or "--create" in args:
        idx = args.index("-c" if "-c" in args else "--create")
        if idx + 1 >= len(args):
            raise CommandFailure("fatal: missing branch name for --create\n")
        name = args[idx + 1]
        if name in repo.branches:
            return f"fatal: a branch named '{name}' already exists\n"
        if repo.HEAD_hash() is None:
            raise CommandFailure("fatal: a branch cannot be started from nothing\n")
        try:
            repo.create_branch(name)
        except RuntimeError:
            return f"fatal: a branch named '{name}' already exists\n"
        return f"Switched to a new branch '{name}'\n"
    if "--detach" in args:
        idx = args.index("--detach")
        if idx + 1 >= len(args):
            raise CommandFailure("fatal: missing commit hash for --detach\n")
        hash_prefix = args[idx + 1]
        match = [h for h in repo.commits if h.startswith(hash_prefix)]
        if not match:
            return f"fatal: '{hash_prefix}' is not a commit\n"
        tip = match[0]
        old = repo.current_branch()
        repo.head = tip
        repo.apply_tree(repo.commits[tip].tree)
        repo.index = dict(repo.commits[tip].tree)
        repo.conflict = None
        return f"Switched to detached HEAD at {tip[:7]}\n"
    if not args:
        return "fatal: missing branch name\n"
    name = args[0]
    return _switch_to(repo, name)


def _switch_to(repo: Repository, name: str) -> str:
    if name not in repo.branches:
        # maybe a commit hash -> detached checkout
        match = [h for h in repo.commits if h.startswith(name)]
        if match:
            tip = match[0]
            repo.head = tip
            repo.apply_tree(repo.commits[tip].tree)
            repo.index = dict(repo.commits[tip].tree)
            repo.conflict = None
            return f"Switched to detached HEAD at {tip[:7]}\n"
        return f"fatal: a branch named '{name}' does not exist\n"
    try:
        repo.checkout_branch(name)
    except RuntimeError:
        return ("error: Your local changes would be overwritten by checkout.\n"
                "Please commit your changes or stash them before switching.\n")
    return f"Switched to branch '{name}'\n"


def _checkout(repo: Repository, args: List[str]) -> str:
    if "-b" in args or "--create" in args:
        idx = args.index("-b" if "-b" in args else "--create")
        if idx + 1 >= len(args):
            raise CommandFailure("fatal: missing branch name for -b\n")
        name = args[idx + 1]
        if name in repo.branches:
            return f"fatal: a branch named '{name}' already exists\n"
        if repo.HEAD_hash() is None:
            raise CommandFailure("fatal: a branch cannot be started from nothing\n")
        try:
            repo.create_branch(name)
        except RuntimeError:
            return f"fatal: a branch named '{name}' already exists\n"
        return f"Switched to a new branch '{name}'\n"
    if not args:
        return "fatal: missing branch name\n"
    return _checkout_to(repo, args[0])


def _checkout_to(repo: Repository, name: str) -> str:
    if name not in repo.branches:
        match = [h for h in repo.commits if h.startswith(name)]
        if match:
            tip = match[0]
            repo.head = tip
            repo.apply_tree(repo.commits[tip].tree)
            repo.index = dict(repo.commits[tip].tree)
            repo.conflict = None
            return f"Note: switching to a commit means you are in detached HEAD state.\nSwitched to detached HEAD at {tip[:7]}\n"
        return f"fatal: a branch named '{name}' does not exist\n"
    try:
        repo.checkout_branch(name)
    except RuntimeError:
        return ("error: Your local changes would be overwritten by checkout.\n"
                "Please commit your changes or stash them before switching.\n")
    return f"Switched to branch '{name}'\n"


def _merge(repo: Repository, args: List[str]) -> str:
    if not args:
        return "fatal: missing branch name to merge\n"
    target = args[0]
    try:
        status, commit = repo.merge(target)
    except FileNotFoundError:
        return f"fatal: branch '{target}' not found\n"
    if status == "up-to-date":
        return "Already up to date.\n"
    if status == "fast-forward":
        return (f"Updating HEAD\nFast-forward\n"
                f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n")
    if status == "clean":
        return (f"Merge made by 'ort' strategy\n"
                f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n")
    if status == "conflict":
        files = ", ".join(repo.conflict.files)
        return (f"Auto-merging {files}\n"
                f"CONFLICT (content): Merge conflict in {files}\n"
                f"Automatic merge failed; fix conflicts and then commit the result.\n")
    return ""


def _remote(repo: Repository, args: List[str], state: GameState) -> str:
    if not args:
        # git remote (list)
        if not repo.remotes:
            return ""
        return "\n".join(repo.remotes.keys()) + "\n"
    if args[0] == "-v" or args[0] == "--verbose":
        if not repo.remotes:
            return ""
        out = []
        for name, url in repo.remotes.items():
            out.append(f"{name}\t{url} (fetch)")
            out.append(f"{name}\t{url} (push)")
        return "\n".join(out) + "\n"
    if args[0] == "add":
        if len(args) < 3:
            return "usage: git remote add <name> <url>\n"
        name, url = args[1], args[2]
        if name in repo.remotes:
            return f"fatal: remote '{name}' already exists\n"
        repo.add_remote(name, url)
        return ""
    if args[0] == "remove" or args[0] == "rm":
        if len(args) < 2:
            return "usage: git remote remove <name>\n"
        repo.remove_remote(args[1])
        return ""
    if args[0] == "rename":
        return "fatal: rename not supported\n"
    return f"fatal: '{args[0]}' is not a valid remote subcommand\n"


def _clone(state: GameState, args: List[str]) -> str:
    """git clone <url> [<path>]"""
    if not args:
        return "usage: git clone <repository> [<directory>]\n"
    url = args[0]
    name = url.split("/")[-1] if "/" in url else url
    if name.endswith(".git"):
        name = name[:-4]
    target = args[1] if len(args) >= 2 else name

    if "/" not in target:
        target = normpath(f"{state.cwd}/{target}")
    else:
        target = normpath(target)

    if state.fs.exists(target):
        return f"fatal: destination path '{target}' already exists and is not empty\n"

    remote = state.server.get(url)
    if not remote.commits:
        return f"fatal: '{url}' does not appear to be a git repository\n"

    # Create the clone. Use the default branch of the remote ('main').
    branch = "main" if "main" in remote.branches else (list(remote.branches.keys())[0] if remote.branches else "main")
    tip = remote.tip(branch)
    if tip is None:
        return f"fatal: '{url}' does not appear to be a git repository\n"

    state.fs.mkdir(target)
    repo = state.get_repo(target)
    repo.init()
    repo.initialized = True
    # Copy commits into the local repo, keeping the DAG intact.
    ancestors = []
    stack = [tip]
    seen = set()
    while stack:
        h = stack.pop()
        if h in seen:
            continue
        seen.add(h)
        ancestors.append(h)
        for p in remote.commits[h].parents:
            stack.append(p)
    for h in ancestors:
        repo.commits[h] = remote.commits[h]
    repo.branches[branch] = tip
    repo.head = branch
    repo.index = dict(remote.tree_of(tip))
    repo.apply_tree(repo.index)
    repo.add_remote("origin", url)
    return f"Cloning into '{target}'...\nremote: Enumerating objects: {len(ancestors)}, done.\nReceiving objects: 100% ({len(ancestors)}/{len(ancestors)}), done.\n\n"


def _fetch(state: GameState, repo: Repository, args: List[str]) -> str:
    remote_name = args[0] if args else "origin"
    url = repo.remotes.get(remote_name)
    if not url:
        return f"fatal: no remote named '{remote_name}'\n"
    remote = state.server.get(url)
    new_commits = [c for c in remote.commits.values() if c.hash not in repo.commits]
    if not new_commits:
        return f"From {url}\n"
    for commit in new_commits:
        repo.commits[commit.hash] = commit
    branch = "main"
    if remote.branches:
        branch = list(remote.branches.keys())[0]
    return (f"From {url}\n"
            f"  {commit.hash[:7] if commit else '-------'}  {branch} -> FETCH_HEAD\n")


def _pull(state: GameState, repo: Repository, args: List[str]) -> str:
    remote_name = args[0] if args else "origin"
    branch = args[1] if len(args) > 1 else repo.current_branch()
    url = repo.remotes.get(remote_name)
    if not url:
        return f"fatal: no remote named '{remote_name}'\n"
    remote = state.server.get(url)
    r_tip = remote.tip(branch)
    if r_tip is None:
        return f"fatal: no branch '{branch}' on remote '{remote_name}'\n"
    # Fetch first: bring the remote's commits into the local repo.
    _fetch(state, repo, [remote_name])
    local_tip = repo.HEAD_hash()
    if local_tip == r_tip:
        return f"From {url}\nAlready up to date.\n"
    # Temporary merge of the remote branch into the current branch, then clean up.
    repo.branches["__remote__"] = r_tip
    status, commit = repo.merge("__remote__")
    del repo.branches["__remote__"]
    if status == "up-to-date":
        return f"From {url}\nAlready up to date.\n"
    if status == "fast-forward":
        return f"From {url}\nUpdating {local_tip[:7] if local_tip else '0' * 7}..{r_tip[:7]}\nFast-forward\n"
    if status == "clean":
        return (f"From {url}\nUpdating {local_tip[:7] if local_tip else '0' * 7}..{r_tip[:7]}\n"
                f"Merge made by 'ort' strategy\n[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n")
    if status == "conflict":
        files = ", ".join(repo.conflict.files)
        return (f"From {url}\nAuto-merging {files}\n"
                f"CONFLICT (content): Merge conflict in {files}\n"
                f"Automatic merge failed; fix conflicts and then commit the result.\n")
    return ""


def _push(state: GameState, repo: Repository, args: List[str]) -> str:
    if args and args[0] == "-u":
        args = args[1:]
    remote_name = args[0] if args else "origin"
    branch = args[1] if len(args) > 1 else repo.current_branch()
    if args and args[0] == "origin" and repo.remotes.get("origin") is None:
        return "fatal: no remote named 'origin'\n"
    url = repo.remotes.get(remote_name)
    if not url:
        return f"fatal: no remote named '{remote_name}'\n"
    remote = state.server.get(url)
    local_tip = repo.HEAD_hash()
    if local_tip is None:
        return "fatal: nothing to push: No commits yet\n"
    r_tip = remote.tip(branch)
    if r_tip is not None:
        # check that the remote tip is an ancestor of local tip
        ancestors = set()
        stack = [local_tip]
        while stack:
            h = stack.pop()
            if h in ancestors:
                continue
            ancestors.add(h)
            for p in repo.commits[h].parents:
                stack.append(p)
        if r_tip not in ancestors:
            return (f"To {url}\n\n"
                    f" ! [rejected]     {branch} -> {branch} (non-fast-forward)\n"
                    f"error: failed to push some refs to '{url}'\n"
                    f"Trying to push from another machine? Try 'git pull' first.\n")
    ok = remote.copy_from(repo, branch)
    if not ok:
        return (f"To {url}\n\n"
                f" ! [rejected]     {branch} -> {branch}\n"
                f"error: failed to push some refs to '{url}'\n")
    return (f"To {url}\n"
            f"   {r_tip[:7] if r_tip else '0'*7}..{local_tip[:7]}  {branch} -> {branch}\n")


def _restore(repo: Repository, args: List[str]) -> str:
    if not args:
        return "fatal: missing path for restore\n"
    staged = "--staged" in args
    if staged:
        staged_position = args.index("--staged")
        path = args[staged_position + 1] if staged_position + 1 < len(args) else None
        if path is None:
            return "fatal: pathspec required for --staged\n"
        repo.restore(path.lstrip("/"), staged=True)
        return ""
    path = args[0].lstrip("/")
    if not repo.fs.exists(repo.abs_path(path)):
        return f"fatal: path '{path}' did not match any files\n"
    repo.restore(path)
    return ""


def _reset(repo: Repository, args: List[str]) -> str:
    hard = "--hard" in args
    if "--hard" in args:
        repo.reset(hard=True)
        return ""
    return "fatal: unsupported reset option. Use --hard.\n"


def _revert(repo: Repository, args: List[str]) -> str:
    if not args:
        return "fatal: missing commit to revert\n"
    hash_prefix = args[0]
    if hash_prefix.upper() == "HEAD":
        hash_prefix = repo.HEAD_hash() or ""
    match = [h for h in repo.commits if h.startswith(hash_prefix)]
    if not match:
        return f"fatal: commit '{hash_prefix}' not found\n"
    commit = repo.revert(match[0])
    return f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n"


def _stash(repo: Repository, args: List[str]) -> str:
    if not args:
        try:
            repo.stash()
        except RuntimeError:
            return "No changes added to commit, but untracked files present.\n"
        return "Saved working directory state\n"
    if args[0] == "pop":
        try:
            repo.stash_pop()
        except RuntimeError:
            return "No stash entries found.\n"
        return "Restored stashed changes\n"
    if args[0] == "list":
        lines = repo.stash_list()
        return "\n".join(lines) + ("\n" if lines else "")
    return f"fatal: unknown stash action '{args[0]}'\n"


def _rebase(state: GameState, repo: Repository, args: List[str]) -> str:
    if "--continue" in args:
        commit = repo.complete_rebase()
        if commit is None:
            return "fatal: rebase not in conflict state\n"
        return f"Successfully rebased\n[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n"
    if "--abort" in args:
        repo.conflict = None
        # no real rollback; keep working tree as-is
        return "Rebased aborted\n"
    if not args:
        return "fatal: rebase requires a branch\n"
    target = args[0]
    try:
        status, commit = repo.rebase(target)
    except FileNotFoundError:
        return f"fatal: branch '{target}' does not exist\n"
    if status == "up-to-date":
        return "Current branch is up to date.\n"
    if status == "clean":
        return (f"Successfully rebased\n[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n")
    if status == "conflict":
        files = ", ".join(repo.conflict.files)
        return (f"Auto-merging {files}\n"
                f"CONFLICT (content): Merge conflict in {files}\n"
                f"Rebasing requires you to resolve and 'git rebase --continue'.\n")
    if status == "fast-forward":
        return ("Fast-forwarding\n"
                f"[{repo.current_branch()}] {repo.HEAD_hash()[:7]}\n")
    return ""


def _cherry_pick(state: GameState, repo: Repository, args: List[str]) -> str:
    if "--continue" in args:
        commit = repo.conflict and repo.complete_cherry_pick_continue()
        return ""
    if not args:
        return "fatal: missing commit to cherry-pick\n"
    hash_prefix = args[0]
    if hash_prefix.upper() == "HEAD":
        hash_prefix = repo.HEAD_hash() or ""
    match = [h for h in repo.commits if h.startswith(hash_prefix)]
    if not match:
        return f"fatal: commit '{hash_prefix}' not found\n"
    status, commit = repo.cherry_pick(match[0])
    if status == "up-to-date":
        return "Already applied on this branch\n"
    return f"[{repo.current_branch()} {commit.hash[:7]}] {commit.message}\n"


# ---------------------------------------------------------------------------
# Shell-like commands (filesystem level)
# ---------------------------------------------------------------------------

def _shell(state: GameState, argv: List[str]) -> str:
    cmd = argv[0]
    args = argv[1:]

    if cmd == "clear":
        return ""
    if cmd == "pwd":
        return state.pwd() + "\n"
    if cmd == "cd":
        target = args[0] if args else ""
        try:
            if target == "~" or target == "~/":
                state.cwd = "/home/" + state.username
                return ""
            if target == "..":
                state.cwd = normpath("/".join([state.cwd.rstrip("/"), ".."]))
            elif target == "." or target == "":
                pass
            else:
                state.cd(target)
        except FileNotFoundError as e:
            return f"bash: cd: {target}: No such file or directory\n"
        except NotADirectoryError:
            return f"bash: cd: {target}: Not a directory\n"
        return ""
    if cmd == "ls":
        include_hidden = "-a" in args or "--all" in args
        target = next((a for a in args if not a.startswith("-")), ".")
        try:
            abs_path = normpath(f"{state.cwd}/{target}") if not target.startswith("/") else normpath(target)
            if target == ".":
                abs_path = state.cwd
            names = state.fs.listdir(abs_path, include_hidden=include_hidden)
            lines = [n if not n.startswith(".") else n for n in names]
            return "\n".join(lines) + ("\n" if lines else "")
        except FileNotFoundError:
            return f"ls: cannot access '{target}': No such file or directory\n"
        except NotADirectoryError:
            return f"ls: cannot access '{target}': Not a directory\n"
    if cmd == "cat":
        if not args:
            return "usage: cat <file>\n"
        try:
            abs_path = normpath(f"{state.cwd}/{args[0]}") if not args[0].startswith("/") else normpath(args[0])
            return state.fs.read_file(abs_path)
        except FileNotFoundError:
            return f"cat: {args[0]}: No such file or directory\n"
        except IsADirectoryError:
            return f"cat: {args[0]}: Is a directory\n"
    if cmd == "touch":
        if not args:
            return "usage: touch <file>\n"
        for name in args:
            abs_path = normpath(f"{state.cwd}/{name}") if not name.startswith("/") else normpath(name)
            if normpath(abs_path) == state.fs.root:
                return "touch: cannot touch '/': No such file or directory\n"
            state.fs.write_file_if_missing(abs_path, "")
        return ""
    if cmd == "mkdir":
        if not args:
            return "usage: mkdir <dir>\n"
        for name in args:
            abs_path = normpath(f"{state.cwd}/{name}") if not name.startswith("/") else normpath(name)
            state.fs.mkdir(abs_path)
        return ""
    if cmd == "rm":
        if not args:
            return "usage: rm <file>\n"
        for name in args:
            abs_path = normpath(f"{state.cwd}/{name}") if not name.startswith("/") else normpath(name)
            try:
                state.fs.rm(abs_path)
            except FileNotFoundError:
                return f"rm: cannot remove '{name}': No such file or directory\n"
        return ""
    if cmd == "echo":
        if not args:
            return "\n"
        redirect_idx = None
        for i, tok in enumerate(args):
            if tok in (">", ">>"):
                redirect_idx = i
                break
        if redirect_idx is not None:
            target = args[redirect_idx + 1] if redirect_idx + 1 < len(args) else None
            text = " ".join(args[:redirect_idx])
            if target is None:
                return "usage: echo <text> > <file>\n"
            abs_path = normpath(f"{state.cwd}/{target}") if not target.startswith("/") else normpath(target)
            if args[redirect_idx] == ">":
                state.fs.write_file(abs_path, text + "\n")
            else:
                current = state.fs.read_file(abs_path) if state.fs.exists(abs_path) else ""
                state.fs.write_file(abs_path, current + text + "\n")
            return ""
        return " ".join(args) + "\n"
    return f"bash: {cmd}: command not found\n"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def run_command(state: GameState, line: str) -> Tuple[str, str]:
    """Execute a command line and return (output, exit_kind)."""
    argv, err = parse(line)
    if err is not None:
        return err, "shell"
    if argv is None:
        return "", "shell"
    if argv[0] == "git":
        try:
            return _cmd_git(state, argv), "git"
        except CommandFailure as e:
            return e.output, "git"
        except FileNotFoundError as e:
            return f"fatal: {e}\n", "git"
        except Exception as e:
            return f"fatal: {e}\n", "git"
    if argv[0] in ("cd", "pwd", "ls", "cat", "touch", "mkdir", "rm", "echo", "clear"):
        try:
            return _shell(state, argv), "shell"
        except FileNotFoundError as e:
            return f"bash: {argv[0]}: {e}\n", "shell"
        except Exception as e:
            return f"bash: {argv[0]}: {e}\n", "shell"
    return _shell(state, argv), "shell"
