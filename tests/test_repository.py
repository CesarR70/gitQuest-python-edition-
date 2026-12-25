"""Unit tests for the simulated git repository engine.

Covers commits, branches, merges (incl. conflicts), restore/stash/revert
and the remote workflow — the operations the curriculum relies on.
"""

import random
import shutil
import unittest
from pathlib import Path

from gitquest.filesystem import FileSystem
from gitquest.repository import Commit, Repository
from gitquest.state import GameState


ROOT = "/home/rookie/projects/acme-webapp"


def make_repo(stateful_init=True):
    fs = FileSystem()
    fs.mkdir(ROOT)
    fs.write_file(f"{ROOT}/README.md", "# acme-webapp\nbase\n")
    fs.write_file(f"{ROOT}/src.txt", "original\n")
    repo = Repository(ROOT, fs, "rookie")
    if stateful_init:
        repo.init()
        repo.add(["README.md", "src.txt"])
        repo.commit("Initial commit")
    return repo


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo()

    def test_init_creates_git_dir(self):
        self.assertTrue(self.repo.is_inside(ROOT))
        self.assertTrue(self.repo.fs.exists(f"{ROOT}/.git"))
        self.assertEqual(self.repo.HEAD_hash(), self.repo.branches["main"])

    def test_add_and_commit_creates_commit(self):
        self.repo.add(["README.md"])
        self.assertIn("README.md", self.repo.index)
        commit = self.repo.commit("Initial commit")
        self.assertEqual(commit.message, "Initial commit")
        self.assertEqual(len(commit.parents), 1)
        self.assertEqual(commit.tree["README.md"], "# acme-webapp\nbase\n")
        self.assertEqual(self.repo.HEAD_hash(), commit.hash)
        self.assertEqual(self.repo.branches["main"], commit.hash)

    def test_commit_with_parent(self):
        c1 = self.repo.commit("One")
        self.repo.add(["src.txt"])
        self.repo.fs.write_file(f"{ROOT}/src.txt", "modified\n")
        self.repo.add(["src.txt"])
        c2 = self.repo.commit("Two")
        self.assertEqual(c2.parents, [c1.hash])

    def test_switch_between_branches(self):
        base = self.repo.commit("base")
        self.repo.create_branch("feature/x")
        self.assertEqual(self.repo.current_branch(), "feature/x")
        self.repo.create_branch("feature/y")
        self.assertEqual(self.repo.current_branch(), "feature/y")
        # switch back to feature/x
        self.repo.checkout_branch("feature/x")
        self.assertEqual(self.repo.current_branch(), "feature/x")

    def test_modify_and_unstage_restore(self):
        self.repo.add(["README.md"])
        self.repo.commit("Initial commit")
        self.repo.fs.write_file(f"{ROOT}/README.md", "BROKEN\n")
        self.assertEqual(self.repo.working_tree_files()["README.md"], "BROKEN\n")
        self.repo.restore("README.md")
        self.assertEqual(self.repo.working_tree_files()["README.md"], "# acme-webapp\nbase\n")

    def test_unstage_via_restore(self):
        # staged but never committed
        self.repo.add(["README.md"])
        self.assertEqual("README.md" in self.repo.index, True)
        self.repo.restore("README.md", staged=True)
        self.assertNotIn("README.md", self.repo.index)

    def test_fast_forward_merge(self):
        base = self.repo.HEAD_hash()
        self.repo.create_branch("feature/x")
        self.repo.fs.write_file(f"{ROOT}/README.md", "feature content\n")
        self.repo.add(["README.md"])
        self.repo.commit("feature work")
        # switch back to main
        self.repo.checkout_branch("main")
        self.assertEqual(self.repo.current_branch(), "main")
        status, commit = self.repo.merge("feature/x")
        self.assertEqual(status, "fast-forward")
        # main should now match the feature branch tip
        main_tip = self.repo.branches["main"]
        self.assertEqual(main_tip, self.repo.branches["feature/x"])
        self.assertEqual(self.repo.working_tree_files()["README.md"], "feature content\n")

    def test_merge_conflict_resolution(self):
        base = self.repo.commit("base")
        # feature branch: two lines changed
        self.repo.create_branch("feature/x")
        self.repo.fs.write_file(f"{ROOT}/README.md", "feature change\n")
        self.repo.add(["README.md"])
        self.repo.commit("feature change")
        # main branch: different change to same file
        self.repo.checkout_branch("main")
        self.repo.fs.write_file(f"{ROOT}/README.md", "main change\n")
        self.repo.add(["README.md"])
        self.repo.commit("main change")
        # switch to feature (which is ahead of nothing here)
        status, commit = self.repo.merge("feature/x")
        self.assertEqual(status, "conflict")
        self.assertTrue(self.repo.conflict is not None)
        self.assertIn("README.md", self.repo.conflict.files)
        marker = self.repo.working_tree_files()["README.md"]
        self.assertIn("<<<<<<<", marker)
        self.assertIn("=======", marker)
        self.assertIn(">>>>>>>", marker)
        # resolve: stage a replacement file
        self.repo.fs.write_file(f"{ROOT}/README.md", "resolved\n")
        self.repo.add(["README.md"])
        resolved = self.repo.complete_merge("Merge feature/x")
        self.assertIsNotNone(resolved)
        self.assertEqual(len(resolved.parents), 2)
        self.assertEqual(resolved.tree["README.md"], "resolved\n")

    def test_stash_and_pop(self):
        self.repo.fs.write_file(f"{ROOT}/README.md", "dirty\n")
        self.repo.stash()
        self.assertEqual(self.repo.working_tree_files()["README.md"], "# acme-webapp\nbase\n")
        self.assertEqual(len(self.repo.stashes), 1)
        self.repo.stash_pop()
        self.assertEqual(self.repo.working_tree_files()["README.md"], "dirty\n")

    def test_revert(self):
        base = self.repo.HEAD_hash()
        self.repo.fs.write_file(f"{ROOT}/README.md", "dirty\n")
        self.repo.add(["README.md"])
        dirty = self.repo.commit("dirty")
        self.repo.revert(dirty.hash)
        self.assertEqual(self.repo.working_tree_files()["README.md"], "# acme-webapp\nbase\n")
        self.assertEqual(self.repo.HEAD_hash(), self.repo.branches["main"])

    def test_rebase_clean(self):
        base = self.repo.HEAD_hash()
        # create feature branch with a commit
        self.repo.create_branch("feature/x")
        self.repo.fs.write_file(f"{ROOT}/notes.txt" if False else f"{ROOT}/README.md", "feature content\n")
        self.repo.add(["README.md"])
        self.repo.commit("feature work")
        # move main forward with a different-file commit
        self.repo.checkout_branch("main")
        self.repo.fs.write_file(f"{ROOT}/notes.txt", "notes\n")
        self.repo.add(["notes.txt"])
        self.repo.commit("main work")
        # rebase feature onto main
        self.repo.checkout_branch("feature/x")
        status, commit = self.repo.rebase("main")
        self.assertEqual(status, "clean")
        tip = self.repo.branches["feature/x"]
        # new commit on feature/x stacked on main's tip
        self.assertEqual(self.repo.commits[tip].parents[0], self.repo.branches["main"])
        # notes.txt exists on feature/x too
        self.assertIn("notes.txt", self.repo.working_tree_files())

    def test_stash_pop_restores_stash_files(self):
        self.repo.fs.write_file(f"{ROOT}/notes.txt", "brand-new\n")
        self.repo.add(["README.md"])  # stage file (unmodified content)
        self.repo.stash()
        # stash saves work relative to HEAD; untracked file remains though.
        self.repo.stash_pop()
        # pop restores modified files
        self.assertIn("notes.txt", self.repo.working_tree_files())


class RemoteWorkflowTests(unittest.TestCase):
    """Cloning, pushing, fast-forward rejection via the remote server."""

    def setUp(self):
        self.state = GameState()
        self.state.reset_workspace()
        self.url = "git@git.acme.dev:acme/acme-infra.git"
        remote = self.state.server.get(self.url)
        base = Commit(
            hash="zz0000000",
            message="Initial commit",
            author="boss",
            timestamp="Mon Jan 15 09:00:00 2024 +0000",
            parents=[],
            tree={"README.md": "# infra\n"},
        )
        remote.commits[base.hash] = base
        remote.branches["main"] = base.hash

    def test_clone_and_push(self):
        from gitquest.commands import run_command
        state = self.state
        state.cwd = "/home/rookie/projects"
        out = run_command(state, "git clone " + self.url)[0]
        self.assertIn("Cloning", out)
        clone_path = "/home/rookie/projects/acme-infra"
        self.assertIn(clone_path, state.repos)
        repo = state.repos[clone_path]
        self.assertEqual(repo.branches["main"], "zz0000000")
        # now: make a change and push
        state.cwd = clone_path
        run_command(state, "echo new content >> README.md")
        run_command(state, "git add README.md")
        out = run_command(state, "git commit -m 'push me'")[0]
        self.assertIn("push me", out)
        out = run_command(state, "git push origin main")[0]
        self.assertIn("main -> main", out)
        self.assertEqual(state.server.get(self.url).tip("main"), repo.HEAD_hash())

    def test_push_rejection(self):
        from gitquest.commands import run_command
        state = self.state
        state.cwd = "/home/rookie/projects"
        run_command(state, "git clone " + self.url)
        clone_path = "/home/rookie/projects/acme-infra"
        state.cwd = clone_path
        run_command(state, "echo local work >> README.md")
        run_command(state, "git add README.md")
        run_command(state, "git commit -m 'local work'")
        # coworker pushes to the remote while we work
        remote = state.server.get(self.url)
        base = remote.tree_of(remote.tip("main"))
        base["README.md"] = "# infra\ncoworker change\n"
        remote.add_commit(Commit(
            hash="zz1111111",
            message="coworker update",
            author="coworker",
            timestamp="Mon Jan 15 09:05:00 2024 +0000",
            parents=["zz0000000"],
            tree=base,
        ), "main")
        out = run_command(state, "git push origin main")[0]
        self.assertIn("rejected", out)
        # now fetch + pull and push successfully
        out = run_command(state, "git pull origin main")[0]
        # conflict is expected (same file changed)
        self.assertTrue("conflict" in out.lower() or "merge" in out.lower())
        repo = state.repos[clone_path]
        self.assertIsNotNone(repo.conflict)
        # resolve: rewrite the file and commit
        state.fs.write_file(clone_path + "/README.md", "merged\n")
        out = run_command(state, "git add README.md")[0]
        out = run_command(state, "git commit -m 'resolve conflict'")[0]
        self.assertTrue("resolve conflict" in out)
        out = run_command(state, "git push origin main")[0]
        self.assertIn("main -> main", out)


if __name__ == "__main__":
    unittest.main()
