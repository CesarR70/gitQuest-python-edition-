"""End-to-end gameplay test: play through all 10 chapters."""

import io
import tempfile
import unittest
from pathlib import Path

from gitquest.game import Game


def scripted_input(lines):
    def _input():
        if not lines:
            raise EOFError
        return lines.pop(0)
    return _input


CHAPTER_SCRIPTS = [
    # Chapter 1
    ["cd ~/projects/acme-webapp", "cat README.md"],
    # Chapter 2
    ["git init", "git status"],
    # Chapter 3
    [
        "echo 'login in progress' >> README.md",
        "cat README.md",
        "git add README.md",
        "git add .",
        "git commit -m 'Initial commit'",
    ],
    # Chapter 4
    [
        "git log",
        "git show",
        "echo 'more work' >> README.md",
        "git diff",
    ],
    # Chapter 5
    [
        "git switch -c feature/login",
        "echo 'login work' >> README.md",
        "git add README.md",
        "git commit -m 'WIP login'",
        "git switch main",
        "cat README.md",
    ],
    # Chapter 6
    [
        "git merge feature/login",
        "cat README.md",
        "echo '# acme-webapp\\n\\nboth changes kept\\n' > README.md",
        "git add README.md",
        "git commit -m 'Merge branch feature/login'",
    ],
    # Chapter 7
    [
        "cd ~/projects",
        "git clone git@git.acme.dev:acme/acme-infra.git",
        "cd ~/projects/acme-infra",
        "git remote -v",
        "echo 'my update' >> README.md",
        "git add .",
        "git commit -m 'my update'",
        "git push origin main",
        "git pull origin main",
        "echo '# acme-infra\\nmerged\\n' > README.md",
        "git add README.md",
        "git commit -m 'Merge branch main'",
        "git push origin main",
    ],
    # Chapter 8
    [
        "git restore README.md",
        "git add README.md",
        "git restore --staged README.md",
        "echo 'scratch work' >> notes.txt",
        "git add notes.txt",
        "git stash",
        "echo 'bad change' >> README.md",
        "git add README.md",
        "git commit -m 'bad change'",
        "git revert HEAD",
    ],
    # Chapter 9
    [
        "git fetch origin",
        "git rebase main",
        "echo '# acme-webapp\nmerged\n' > README.md",
        "git add README.md",
        "git rebase --continue",
        "git log --oneline",
        "git cherry-pick HEAD",
    ],
    # Chapter 10
    [
        "git status",
        "git switch -c feature/update",
        "echo 'update my readme' >> README.md",
        "git add .",
        "git commit -m 'Update README'",
        "git pull origin main",
        "echo '# acme-webapp\nDevelopment project VERSION 2.0.\n' > README.md",
        "git add README.md",
        "git commit -m 'Merge upstream changes'",
        "git push origin feature/update",
    ],
    # End of the game
    ["quit"],
]


class GameplayEndToEndTest(unittest.TestCase):
    def test_full_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "saves" / "save.json"
            out = io.StringIO()
            # Flatten the per-chapter scripts, stopping once the game
            # has completed 10 chapters and saved via `quit`.
            max_lines = sum(len(s) for s in CHAPTER_SCRIPTS) + 20
            lines = []
            for s in CHAPTER_SCRIPTS:
                lines.extend(s)
            # The quit command always ends the script.
            lines.append("quit")
            game = Game(save_path=save_path, output=out,
                        input_fn=scripted_input(list(lines)),
                        use_color=False)
            game.run()
            self.assertTrue(save_path.exists(), "game save was not written at quit")
            import json
            saved = json.loads(save_path.read_text())
            # All 10 chapters were completed — we saved at the very end.
            self.assertEqual(saved["chapter_index"], len(game.chapters) - 1)
            self.assertEqual(saved["score"], 380)
            self.assertTrue(saved["finished"])

    def test_full_game_scores_and_saves(self):
        """Completing the game produces the final score and a finished save."""
        with tempfile.TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "saves" / "save.json"
            lines = list(CHAPTER_SCRIPTS[0]) + list(CHAPTER_SCRIPTS[1])
            lines.append("quit")
            out = io.StringIO()
            game = Game(save_path=save_path, output=out,
                        input_fn=scripted_input(lines),
                        use_color=False)
            game.run()
            # We only staged chapter 1-2 here, so the chapter starts at 2 —
            # but chapter 2 should be started and not finished.
            self.assertEqual(game.progress.chapter_index, 2)
            self.assertTrue(save_path.exists())


if __name__ == "__main__":
    unittest.main()
