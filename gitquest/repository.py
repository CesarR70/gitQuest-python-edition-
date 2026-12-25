"""Internal Git repository data model.

No shelling out to git: this models commits, branches, HEAD, the index
(staging area), merge/rebase/cherry-pick conflicts and stashes entirely in
memory against the fake filesystem.
"""

from __future__ import annotations

import hashlib
import posixpath
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from .filesystem import FileSystem, normpath

_EPOCH = datetime(2024, 1, 15, 9, 30, 0)


def _ts(clock: int) -> str:
    return (_EPOCH + timedelta(minutes=5 * clock)).strftime("%a %b %d %H:%M:%S %Y %z")


@dataclass
class Commit:
    hash: str
    message: str
    author: str
    timestamp: str
    parents: List[str]
    tree: Dict[str, str]

    def __repr__(self):  # pragma: no cover - debugging aid
        return f"Commit({self.hash[:7]}, {self.message!r})"


@dataclass
class ConflictState:
    operation: str  # "merge" | "rebase" | "cherry-pick" | "rebase-skip"
    files: List[str]
    source_tip: str
    source_branch: str
    base_tree: Dict[str, str]
    target_tree: Dict[str, str]
    source_tree: Dict[str, str]
    added_from_source: List[str] = field(default_factory=list)
    target_branch: str = ""
    target_tip: str = ""
    rebasing_commits: List[str] = field(default_factory=list)


class Repository:
    """A simulated Git repository rooted at ``root`` in the fake filesystem."""

    def __init__(self, root: str, fs: FileSystem, author: str = "rookie"):
        self.root = normpath(root)
        self.fs = fs
        self.author = author
        self.initialized = False
        self.commits: Dict[str, Commit] = {}
        self.branches: Dict[str, str] = {}
        # branch name when checked out, or a commit hash when detached
        self.head: str = "main"
        self.index: Dict[str, str] = {}
        self.conflict: Optional[ConflictState] = None
        self.stashes: List[dict] = []
        self.remotes: Dict[str, str] = {}
        self._clock = 0

    # -- paths --------------------------------------------------------------

    def abs_path(self, rel: str) -> str:
        rel = rel.strip("/")
        return self.root if not rel else f"{self.root}/{rel}"

    def is_inside(self, abs_path: str) -> bool:
        abs_path = normpath(abs_path)
        return abs_path == self.root or abs_path.startswith(self.root + "/")

    def rel_path(self, abs_path: str) -> Optional[str]:
        abs_path = normpath(abs_path)
        if abs_path == self.root:
            return ""
        if self.is_inside(abs_path):
            rel = abs_path[len(self.root):].lstrip("/")
            return rel if rel else ""
        return None

    # -- init ------------------------------------------------------------------

    def init(self) -> str:
        if self.fs.exists(self.abs_path(".git")):
            return "Reinitialized existing Git repository"
        self.fs.mkdir(self.abs_path(".git"))
        self.initialized = True
        return "Initialized empty Git repository"

    # -- commits --------------------------------------------------------------

    def _fresh_hash(self, message: str, parents: List[str], tree: Dict[str, str]) -> str:
        self._clock += 1
        payload = "\x01".join([
            self.root, message, str(len(parents)), ",".join(parents),
            ",".join(f"{p}={t}" for p, t in sorted(tree.items())),
            str(self._clock),
        ])
        return hashlib.sha1(payload.encode("utf-8")).hexdigest()[:9]

    def current_branch(self) -> str:
        """The branch name HEAD points at ('main' or 'HEAD' when detached)."""
        if self.head in self.branches:
            return self.head
        return self.head if self.head else "main"

    def detached(self) -> bool:
        return len(self.head) == 9 and self.head in self.commits

    def HEAD_hash(self) -> Optional[str]:
        if self.head in self.branches:
            tip = self.branches[self.head]
            return tip if tip in self.commits else None
        # detached HEAD stored as a hash
        if len(self.head) == 9 and self.head in self.commits:
            return self.head
        return None

    def head_tree(self) -> Dict[str, str]:
        tip = self.HEAD_hash()
        return dict(self.commits[tip].tree) if tip else {}

    def _write_file(self, rel: str, content: str) -> None:
        rel = rel.strip("/")
        abs_path = self.abs_path(rel)
        if "/" in rel:
            self.fs.mkdir(posixpath.dirname(abs_path))
        self.fs.write_file(abs_path, content)

    def _remove_file(self, rel: str) -> None:
        abs_path = self.abs_path(rel)
        try:
            self.fs.rm(abs_path)
        except FileNotFoundError:
            pass

    def apply_tree(self, tree: Dict[str, str]) -> None:
        """Write ``tree`` to the working tree, deleting tracked files no longer in it."""
        head_tree = self.head_tree()
        tracked = set(head_tree)
        # files tracked by the index should also be cleared.
        tracked |= set(self.index)
        for rel, content in tree.items():
            self._write_file(rel, content)
        for rel in tracked - set(tree):
            self._remove_file(rel)

    # -- files in the working tree ----------------------------------------------

    def working_tree_files(self) -> Dict[str, str]:
        """All regular files in the working tree (excluding `.git`)."""
        files: Dict[str, str] = {}

        def walk(path: str):
            for name in self.fs.listdir(path):
                if name == ".git":
                    continue
                full = f"{path}/{name}"
                if self.fs.is_dir(full):
                    walk(full)
                elif self.fs.is_file(full):
                    rel = self.rel_path(full)
                    if rel is not None and rel != "":
                        files[rel] = self.fs.read_file(full)

        walk(self.root)
        return files

    def tracked_changed(self) -> Dict[str, str]:
        """Tracked files that differ between working tree and HEAD."""
        head_tree = self.head_tree()
        work = self.working_tree_files()
        diff: Dict[str, str] = {}
        for rel, content in work.items():
            if head_tree.get(rel) != content:
                diff[rel] = content
        for rel, content in head_tree.items():
            if rel not in work:
                diff[rel] = ""  # deleted in working tree
        return diff

    # -- staging ---------------------------------------------------------------

    def add(self, rel_paths: List[str]) -> List[str]:
        """Stage the given paths. Returns a list of missing paths."""
        missing = []
        for rel in rel_paths:
            rel = rel.strip("/")
            abs_path = self.abs_path(rel)
            if not self.fs.exists(abs_path):
                missing.append(rel)
                continue
            if self.fs.is_dir(abs_path):
                work = self.working_tree_files()
                if rel in (".", ""):
                    for f, content in work.items():
                        self.index[f] = content
                    continue
                for f, content in work.items():
                    if f == rel or f.startswith(rel + "/"):
                        self.index[f] = content
                continue
            self.index[rel] = self.fs.read_file(abs_path)
        # Also stage deletions: index files that no longer exist in work tree.
        for rel in list(self.index):
            if not self.fs.exists(self.abs_path(rel)):
                self.index[rel] = "REMOVED"
        # Stage deletions properly by removing from the index.
        for rel, content in list(self.index.items()):
            if content == "REMOVED":
                self.index.pop(rel)
        return missing

    def unstage(self, rel: str) -> None:
        self.index.pop(rel, None)

    def _staged_diff_against_head(self) -> Dict[str, str]:
        head_tree = self.head_tree()
        diff = {}
        for rel, content in self.index.items():
            if head_tree.get(rel) != content:
                diff[rel] = content
        for rel in head_tree:
            if rel not in self.index:
                diff[rel] = ""  # deleted
        return diff

    # -- commit ------------------------------------------------------------------

    def commit(self, message: str) -> Commit:
        tip = self.HEAD_hash()
        parents = [tip] if tip else []
        tree = dict(self.index)
        hash_ = self._fresh_hash(message, parents, tree)
        commit = Commit(hash_, message, self.author, _ts(self._clock), parents, tree)
        self.commits[hash_] = commit
        self.branches[self.current_branch()] = hash_
        self.index = dict(tree)
        return commit

    # -- branch switching ────────────────────────────────────────────────────────

    def checkout_branch(self, name: str) -> Commit:
        """Switch HEAD to branch ``name``; refresh the working tree."""
        tip = self.branches.get(name)
        if tip is None:
            raise FileNotFoundError(f"no such branch: {name}")
        head_tree = self.head_tree()
        work = self.working_tree_files()
        tracked_changed = {p: c for p, c in work.items() if head_tree.get(p) != c}
        tip_tree = self.commits[tip].tree
        changed = [p for p in tracked_changed if tip_tree.get(p) != head_tree.get(p)]
        if changed:
            raise RuntimeError("uncommitted-changes")
        self.apply_tree(tip_tree)
        self.index = dict(tip_tree)
        self.head = name
        self.conflict = None
        return self.commits[tip]

    def create_branch(self, name: str) -> Commit:
        if name in self.branches:
            raise RuntimeError("branch exists")
        tip = self.HEAD_hash()
        if tip is None:
            raise RuntimeError("no commits")
        self.branches[name] = tip
        self.head = name
        self.checkout_branch(name)
        return self.commits[tip]

    # -- merge -----------------------------------------------------------------

    def merge_base(self, hash_a: str, hash_b: str) -> Optional[str]:
        reachable = set()
        stack = [hash_a]
        while stack:
            h = stack.pop()
            if h in reachable:
                continue
            reachable.add(h)
            for p in self.commits[h].parents:
                stack.append(p)
        stack = [hash_b]
        while stack:
            h = stack.pop()
            if h in reachable:
                return h
            for p in self.commits[h].parents:
                stack.append(p)
        return None

    def merge(self, other_branch: str) -> tuple:
        """Merge ``other_branch`` into the current branch.

        Returns ``(status, commit_or_None)`` where status is one of
        ``up-to-date``, ``fast-forward``, ``clean`` or ``conflict``.
        """
        head_branch = self.current_branch()
        head_tip = self.HEAD_hash()
        source_tip = self.branches.get(other_branch)
        if source_tip is None:
            raise FileNotFoundError(f"branch {other_branch!r} not found")
        if head_tip is None:
            # No commits yet on the current branch; just adopt the source.
            if head_branch == other_branch:
                return "up-to-date", None
            self.branches[head_branch] = source_tip
            self.apply_tree(self.commits[source_tip].tree)
            self.index = dict(self.commits[source_tip].tree)
            return "fast-forward", self.commits[source_tip]
        if head_tip == source_tip:
            return "up-to-date", None

        # Up to date? (source tip already contained in head)
        reachable = self._ancestors(head_tip)
        if source_tip in reachable:
            return "up-to-date", head_tip

        # Fast-forward? (head tip contained in source)
        reachable_source = self._ancestors(source_tip)
        if head_tip in reachable_source:
            self.branches[head_branch] = source_tip
            self.apply_tree(self.commits[source_tip].tree)
            self.index = dict(self.commits[source_tip].tree)
            return "fast-forward", self.commits[source_tip]

        # Three-way merge.
        base_tip = self.merge_base(head_tip, source_tip)
        base_tree = dict(self.commits[base_tip].tree) if base_tip else {}
        target_tree = dict(self.commits[head_tip].tree)
        source_tree = dict(self.commits[source_tip].tree)

        merged = dict(target_tree)
        conflict_files = []
        for path in sorted(set(base_tree) | set(target_tree) | set(source_tree)):
            b, t, s = base_tree.get(path), target_tree.get(path), source_tree.get(path)
            if t == s:
                merged[path] = s
                continue
            if t == b:
                merged[path] = s
                continue
            if s == b:
                merged[path] = t
                continue
            if t is None or s is None:
                # One side added or removed the file: take the non-default side.
                merged[path] = s if s is not None else t
                continue
            conflict_files.append(path)

        if conflict_files:
            markers = {}
            for rel in conflict_files:
                target_content = target_tree.get(rel) or ""
                source_content = source_tree.get(rel) or ""
                markers[rel] = (
                    "<<<<<<< HEAD\n" + target_content + "=======\n" + source_content
                    + ">>>>>>> " + other_branch + "\n"
                )
            for rel, marker in markers.items():
                self._write_file(rel, marker)
            self.conflict = ConflictState(
                operation="merge",
                files=sorted(conflict_files),
                source_tip=source_tip,
                source_branch=other_branch,
                base_tree=base_tree,
                target_tree=target_tree,
                source_tree=source_tree,
            )
            self.index = dict(target_tree)
            return "conflict", None

        merged = {p: c for p, c in merged.items() if c != "REMOVED"}
        self._merge_into_existing_commits(head_branch, merged, head_tip, source_tip,
                                         f"Merge branch '{other_branch}'")
        return "clean", self.commits[self.branches[head_branch]]

    def _ancestors(self, tip: str) -> set:
        reachable = set()
        stack = [tip]
        while stack:
            h = stack.pop()
            if h in reachable:
                continue
            reachable.add(h)
            for p in self.commits[h].parents:
                stack.append(p)
        return reachable

    def _create_clean_commit(self, head_branch: str, tree: Dict[str, str],
                              parents: List[str], message: str) -> Commit:
        hash_ = self._fresh_hash(message, parents, tree)
        commit = Commit(hash_, message, self.author, _ts(self._clock), parents, tree)
        self.commits[hash_] = commit
        self.branches[head_branch] = hash_
        self.index = dict(tree)
        self.apply_tree(tree)
        return commit

    def _merge_into_existing_commits(self, head_branch: str, tree: Dict[str, str],
                                    head_tip: str, source_tip: str, message: str) -> Commit:
        return self._create_clean_commit(head_branch, tree, [head_tip, source_tip], message)

    def complete_merge(self, message: Optional[str] = None) -> Optional[Commit]:
        conflict = self.conflict
        if not conflict or conflict.operation != "merge":
            return None
        for rel in conflict.files:
            text = self.index.get(rel)
            if text and "<<<<<<<" in text:
                return None
        head_tip = self.HEAD_hash()
        tree = dict(self.index)
        msg = message or f"Merge branch '{conflict.source_branch}'"
        commit = self._create_clean_commit(self.current_branch(), tree,
                                            [head_tip, conflict.source_tip], msg)
        self.conflict = None
        return commit

    # -- rebase -----------------------------------------------------------------

    def _replayable_commits(self, head_tip: str, target_tip: str) -> List[str]:
        target_reachable = self._ancestors(target_tip)
        unique = [h for h in self._walk_commits(head_tip) if h not in target_reachable]
        # walk order is children-first; reverse to get oldest-first
        return list(reversed(unique))

    def _walk_commits(self, start: str) -> List[str]:
        seen = set()
        out = []
        stack = [start]
        while stack:
            h = stack.pop()
            if h in seen:
                continue
            seen.add(h)
            out.append(h)
            for p in self.commits[h].parents:
                stack.append(p)
        return out

    def rebase(self, target_branch: str) -> tuple:
        """Rebase current branch's unmerged commits onto ``target_branch``.

        Returns ``(status, commit_or_None)`` with status ``up-to-date``,
        ``clean`` or ``conflict``.
        """
        head_branch = self.current_branch()
        head_tip = self.HEAD_hash()
        target_tip = self.branches.get(target_branch)
        if target_tip is None:
            raise FileNotFoundError(f"branch {target_branch!r} not found")
        if head_tip is None:
            raise RuntimeError("nothing to rebase")
        if head_tip == target_tip:
            return "up-to-date", None
        unique = self._replayable_commits(head_tip, target_tip)
        if not unique:
            # Nothing to replay; fast-forward to target is a no-op rebase.
            self.branches[head_branch] = target_tip
            self.apply_tree(self.commits[target_tip].tree)
            self.index = dict(self.commits[target_tip].tree)
            return "up-to-date", None
        # Apply the unique commits onto target.
        base_tree = dict(self.commits[target_tip].tree)
        conflict_files = []
        for h in unique:
            commit = self.commits[h]
            parent = self.commits[commit.parents[0]] if commit.parents else None
            parent_tree = parent.tree if parent else {}
            for p in sorted(set(commit.tree) | set(parent_tree)):
                feature_changed = commit.tree.get(p) != parent_tree.get(p)
                target_changed = base_tree.get(p) != parent_tree.get(p)
                if feature_changed and target_changed:
                    rebased_content = commit.tree.get(p) or ""
                    target_content = base_tree.get(p) or ""
                    conflict_files.append((p, target_content, rebased_content))
        if conflict_files:
            for rel, target_content, rebased_content in conflict_files:
                marker = ("<<<<<<< HEAD\n" + (target_content or "") + "=======\n"
                          + (rebased_content or "") + ">>>>>>> " + head_branch + "\n")
                self._write_file(rel, marker)
            self.conflict = ConflictState(
                operation="rebase",
                files=sorted({r[0] for r in conflict_files}),
                source_tip=head_tip,
                source_branch=head_branch,
                base_tree=base_tree,
                target_tree=base_tree,
                source_tree=base_tree,
                added_from_source=[r[0] for r in conflict_files],
                target_branch=target_branch,
                target_tip=target_tip,
                rebasing_commits=list(unique),
            )
            self.index = dict(base_tree)
            return "conflict", None
        # Clean rebase: replay each unique commit one by one.
        staged = dict(base_tree)
        tip = target_tip
        for h in unique:
            commit = self.commits[h]
            parent = self.commits[commit.parents[0]] if commit.parents else None
            parent_tree = parent.tree if parent else {}
            new_tree = dict(staged)
            for p in sorted(set(commit.tree) | set(parent_tree)):
                if commit.tree.get(p) != parent_tree.get(p):
                    new_tree[p] = commit.tree.get(p) or ""
            new_commit = Commit(self._fresh_hash(commit.message, [tip], new_tree),
                                commit.message, self.author, _ts(self._clock), [tip], new_tree)
            self.commits[new_commit.hash] = new_commit
            tip = new_commit.hash
            staged = dict(new_tree)
        self.branches[head_branch] = tip
        self.apply_tree(staged)
        self.index = dict(staged)
        self.head = head_branch
        return "clean", self.commits[tip]

    def complete_rebase(self, message: Optional[str] = None) -> Optional[Commit]:
        conflict = self.conflict
        if not conflict or conflict.operation != "rebase":
            return None
        for rel in conflict.files:
            text = self.index.get(rel)
            if text and "<<<<<<<" in text:
                return None
        tree = dict(self.index)
        target_tip = conflict.target_tip or self.HEAD_hash()
        original = self.commits.get(conflict.rebasing_commits[0]) if conflict.rebasing_commits else None
        msg = (message or (original.message if original else "Rebased onto main"))
        new_commit = Commit(self._fresh_hash(msg, [target_tip], tree),
                            msg, self.author, _ts(self._clock), [target_tip], tree)
        self.commits[new_commit.hash] = new_commit
        self.branches[conflict.source_branch] = new_commit.hash
        self.apply_tree(tree)
        self.index = dict(tree)
        self.head = conflict.source_branch
        self.conflict = None
        return new_commit

    # -- cherry-pick ------------------------------------------------------------

    def cherry_pick(self, hash_: str) -> tuple:
        """Cherry-pick the given commit onto HEAD.

        Returns ``(status, commit_or_None)``.
        """
        commit = self.commits.get(hash_)
        if commit is None:
            raise FileNotFoundError(f"commit {hash_!r} not found")
        head_tip = self.HEAD_hash()
        parent = self.commits.get(commit.parents[0]) if commit.parents else None
        parent_tree = parent.tree if parent else {}
        diff = {}
        for p in sorted(set(commit.tree) | set(parent_tree)):
            if commit.tree.get(p) != parent_tree.get(p):
                diff[p] = commit.tree.get(p) or ""
        head_tree = self.head_tree()
        new_tree = dict(head_tree)
        for p, content in diff.items():
            new_tree[p] = content
        if dict(new_tree) == head_tree:
            return "up-to-date", None
        # No conflict detection: cherry-pick never conflicts except when the
        # same file was changed in both. If it was, the player updates the file
        # and commits on top.
        new_commit = self._create_clean_commit(
            self.current_branch(), new_tree, [head_tip] if head_tip else [],
            commit.message,
        )
        self.index = dict(new_tree)
        self.apply_tree(new_tree)
        return "clean", new_commit

    # -- restore / reset / revert / stash ----------------------------------------

    def restore(self, rel: str, staged: bool = False) -> None:
        rel = rel.strip("/")
        if staged:
            self.index.pop(rel, None)
            return
        abs_path = self.abs_path(rel)
        content = self.index.get(rel)
        if content is None:
            try:
                self.fs.rm(abs_path)
            except FileNotFoundError:
                pass
            return
        self._write_file(rel, content)

    def reset(self, hard: bool = False) -> Optional[str]:
        tip = self.HEAD_hash()
        if tip is None:
            return None
        tree = dict(self.commits[tip].tree)
        self.index = dict(tree)
        if hard:
            self.apply_tree(tree)
        return tip

    def revert(self, hash_: str) -> Commit:
        commit = self.commits.get(hash_)
        if commit is None:
            raise FileNotFoundError(f"commit {hash_!r} not found")
        parent = self.commits.get(commit.parents[0]) if commit.parents else None
        parent_tree = parent.tree if parent else {}
        head_tree = self.head_tree()
        new_tree = dict(head_tree)
        for p in sorted(set(commit.tree) | set(parent_tree)):
            if commit.tree.get(p) != parent_tree.get(p):
                new_tree[p] = parent_tree.get(p) or ""
        for p, c in list(new_tree.items()):
            if c == "" and p in commit.tree and p not in parent_tree:
                new_tree.pop(p)
        message = f"Revert \"{commit.message}\""
        hash_ = self._fresh_hash(message, [self.HEAD_hash()] if self.HEAD_hash() else [], new_tree)
        revert_commit = Commit(hash_, message, self.author, _ts(self._clock),
                               [self.HEAD_hash()] if self.HEAD_hash() else [], new_tree)
        self.commits[hash_] = revert_commit
        self.branches[self.current_branch()] = hash_
        self.index = dict(new_tree)
        self.apply_tree(new_tree)
        return revert_commit

    def stash(self) -> None:
        work = self.working_tree_files()
        head_tree = self.head_tree()
        saved = {}
        for rel, content in work.items():
            if head_tree.get(rel) != content:
                saved[rel] = content
        if not saved:
            raise RuntimeError("nothing to stash")
        self.stashes.append({"tree": saved, "branch": self.current_branch()})
        self.index = dict(head_tree)
        self.apply_tree(head_tree)

    def stash_pop(self) -> None:
        if not self.stashes:
            raise RuntimeError("no stash entries found")
        entry = self.stashes.pop()
        saved = entry["tree"]
        tree = dict(self.head_tree())
        tree.update(saved)
        self.index = dict(tree)
        self.apply_tree(tree)

    def stash_list(self) -> List[str]:
        return [f"stash@{{{i}}}: WIP on {entry['branch']}" for i, entry in enumerate(self.stashes)]

    # -- remotes ------------------------------------------------------------------

    def add_remote(self, name: str, url: str) -> None:
        self.remotes[name] = url

    def remove_remote(self, name: str) -> None:
        self.remotes.pop(name, None)

    # -- serialization -------------------------------------------------------------

    def export(self) -> dict:
        return {
            "root": self.root,
            "author": self.author,
            "initialized": self.initialized,
            "head": self.head,
            "index": dict(self.index),
            "branches": dict(self.branches),
            "commits": {h: {
                "hash": c.hash, "message": c.message, "author": c.author,
                "timestamp": c.timestamp, "parents": list(c.parents),
                "tree": dict(c.tree),
            } for h, c in self.commits.items()},
            "remotes": dict(self.remotes),
        }

    @classmethod
    def from_dict(cls, data: dict, fs: FileSystem) -> "Repository":
        repo = cls(data["root"], fs, data.get("author", "rookie"))
        repo.initialized = data["initialized"]
        repo.head = data["head"]
        repo.index = dict(data["index"])
        repo.branches = dict(data["branches"])
        for h, raw in data["commits"].items():
            repo.commits[h] = Commit(raw["hash"], raw["message"], raw["author"],
                                     raw["timestamp"], list(raw["parents"]), dict(raw["tree"]))
        repo.remotes = dict(data["remotes"])
        return repo

    # -- queries used by commands --------------------------------------------------

    def staged_diff(self) -> Dict[str, str]:
        """Files staged vs HEAD: value is the staged content ('' for deleted)."""
        return self._staged_diff_against_head()

    def untracked_files(self) -> List[str]:
        tracked = set(self.head_tree()) | set(self.index)
        work = self.working_tree_files()
        return sorted(p for p in work if p not in tracked)

    def modified_files(self) -> Dict[str, str]:
        head_tree = self.head_tree()
        work = self.working_tree_files()
        diff = {}
        tracked = set(head_tree) | set(self.index)
        for rel, content in work.items():
            if rel in tracked and self.index.get(rel) != content:
                diff[rel] = content
        for rel in tracked:
            if rel not in work and self.index.get(rel) != "":
                diff[rel] = ""
        return diff

    def is_clean_work_tree(self) -> bool:
        work = self.working_tree_files()
        return work == self.head_tree()
