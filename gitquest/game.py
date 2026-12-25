"""gitQuest game controller: prompt loop, dispatch, evaluation."""

from __future__ import annotations

import shlex
import sys
from pathlib import Path
from typing import Callable, Optional, TextIO

from . import narrator
from . import colors as c
from .commands import run_command
from .filesystem import normpath
from .progression import Progression, load_chapters
from .save_manager import SAVE_FILE, load_from, save_to
from .state import GameState
from .terminal import Terminal


BANNER = r"""
       _ _    ___                  _
  __ _(_) |_ / _ \ _   _  ___  ___| |_
 / _` | | __| | | | | | |/ _ \/ __| __|
| (_| | | |_| |_| | |_| |  __/\__ \ |_
 \__, |_|\__|\__\_\\__,_|\___||___/\__|
 |___/
                    / "All your hex is over here"
"""


HELP_TEXT = """
Game commands — always available:
  help            show this message
  hint            get a hint for the current objective
  status          show the current chapter and objectives
  objectives      list all objectives in this chapter
  inventory       show score, hints used, and progress
  clear           clear the screen
  quit            save and exit

Git commands — your everyday tools:
  git status / init / add / commit / log / show / diff / branch / switch / checkout
  git merge / remote / clone / fetch / pull / push / restore / reset / revert / stash
  git rebase / cherry-pick

Shell-like commands:
  ls / cd / pwd / cat / mkdir / touch / rm / echo > / echo >>
"""


class Game:
    def __init__(self, save_path: Optional[Path] = None,
                 output: TextIO = sys.stdout,
                 input_fn: Optional[Callable[[], str]] = None,
                 use_color: Optional[bool] = None):
        self.save_path = Path(save_path) if save_path is not None else SAVE_FILE
        self.output = output
        self._input = input_fn if input_fn is not None else input
        if use_color is None:
            import os
            use_color = bool(os.environ.get("TERM", ""))
        self.use_color = use_color
        self.state = GameState()
        self.terminal = Terminal(self.state.username, self.state.hostname, use_color)
        self.chapters = load_chapters()
        self.progress = Progression(self.state, self.chapters)
        self._load_save()

        # Apply the chapter's starting state.
        self.progress.start()
        self._print_splash(resumed=self._resumed)

    # -- startup / save -------------------------------------------------------

    def _load_save(self):
        data = load_from(self.save_path)
        self._resumed = data is not None and not data.get("finished")
        if data is None:
            return
        if data.get("finished"):
            # Saved after the game was completed — start a fresh game.
            return
        self.progress.load_from_dict(data)
        if self.progress.chapter_index >= len(self.chapters):
            self.progress.chapter_index = 0

    def _print_splash(self, resumed: bool):
        with self._redirect_output():
            print(c.bold(c.bg("blue", "  gitQuest")))
            print("")
            print(BANNER)
            print(c.bold("  An Interactive Git Learning Adventure"))
            print("")
            if resumed:
                print(c.green("  Welcome back! Resuming from your saved progress."))
            else:
                print(c.green("  Welcome to gitQuest!"))
            print("")
            for line in narrator.welcome_line():
                print(c.magenta("  " + line))
            print("")
            self._print_chapter_start()

    def _print_chapter_start(self):
        chapter = self.progress.chapter
        print("")
        print(c.bg("green", f"  CHAPTER {chapter.index:02d} — {chapter.title}"))
        print("")
        for line in chapter.story:
            print(c.magenta("  " + line if line else ""))
        if chapter.concept:
            print("")
            print(c.bold(c.bg("blue", "  ─  LEARN  ─")))
            print("")
            for line in chapter.concept:
                print(c.cyan("  " + line if line else ""))
            print("")

    def _print_concept(self):
        chapter = self.progress.chapter
        for line in chapter.concept:
            print(c.cyan("  " + line if line else ""))

    def _print_prompt(self):
        self.terminal.write("")
        print(self.terminal.prompt(self.state.cwd), end="", flush=True)

    def _print_level_complete(self):
        chapter = self.progress.chapter
        print("")
        print(c.bg("green", f"  ✓  Chapter complete — {chapter.title}"))
        print("")
        for line in chapter.completion:
            print(c.green("  " + line if line else ""))
        print("")
        print(c.bold(f"  Score: {self.progress.score}"))
        print("")

    def _print_final_review(self):
        lines = narrator.final_review(self.progress.score, self.progress.hints_used)
        for line in lines:
            print(c.yellow(line))
        print("")
        print(c.bold("  Thanks for playing gitQuest. You may now claim to be Git-fluent."))
        print("")

    def _save(self):
        data = self.progress.to_dict()
        data["finished"] = bool(getattr(self, "_game_finished", False))
        data["chapter_index"] = self.progress.chapter_index
        save_to(self.save_path, data)

    def _chapter_finished(self):
        """Print the completion screen and advance the chapter."""
        self._print_level_complete()
        advanced = self.progress.next_chapter()
        if not advanced:
            # Game complete
            self._game_finished = True
            self._print_final_review()
            data = self.progress.to_dict()
            data["finished"] = True
            save_to(self.save_path, data)
            return True
        # Advance and start the next chapter.
        self._save()
        self.progress.start()
        self._print_chapter_start()
        return False

    # -- commands ---------------------------------------------------------------

    def _handle_game_command(self, cmd_name: str, argv: list) -> None:
        if cmd_name == "quit" or cmd_name == "exit":
            self._save()
            print("")
            print(c.green("  Saving your progress..."))
            print(c.bold("  Until next time. The queen is safe."))
            print("")
            self.finished = True
            return
        if cmd_name == "clear":
            self.terminal.clear()
            return
        if cmd_name == "help":
            print(HELP_TEXT)
            return
        if cmd_name == "hint" or cmd_name == "?":
            print(self.progress.hints())
            return
        if cmd_name == "status":
            self._print_status()
            return
        if cmd_name == "objectives":
            self._print_objectives()
            return
        if cmd_name == "inventory":
            self._print_inventory()
            return
        if cmd_name == "start":
            print("OK. Type something (or `help`).")
            return
        print(c.red("bash: unknown command '" + cmd_name + "'. Try `help`."))

    def _print_status(self):
        chapter = self.progress.chapter
        print(c.bold(f"  Chapter {chapter.index:02d} / {len(self.chapters)} — {chapter.title}"))
        print(c.dim(f"  Completed objectives: {self.progress.chapter.completed_count(self.progress.completed_ids)}/{len(chapter.objectives)}"))
        obj = self.progress.current_objective()
        if obj:
            print(c.green("  Current objective: " + obj.text))
        else:
            print(c.green("  (All objectives completed!)"))
        print(c.dim(f"  Score: {self.progress.score}   Hints used: {self.progress.hints_used}"))

    def _print_objectives(self):
        chapter = self.progress.chapter
        done = set(self.progress.completed_ids)
        for obj in chapter.objectives:
            mark = "✓" if obj.id in done else "·"
            print(f"  {mark} {obj.text}")

    def _print_inventory(self):
        print(c.bold("  Score:          ") + str(self.progress.score))
        print(c.bold("  Chapter:        ") + f"{self.progress.chapter.index:02d} / {len(self.chapters)}")
        print(c.bold("  Completed:      ") + str(self.progress.objectives_completed_total))
        print(c.bold("  Hints used:     ") + str(self.progress.hints_used))
        total = sum(len(ch.objectives) for ch in self.chapters)
        print(c.bold("  Total tasks:    ") + str(total))

    def _evaluate(self, command: str, output: str) -> bool:
        objective, praise = self.progress.evaluate_and_complete(command, output)
        if objective is None:
            return False
        print("")
        print(c.green("  ✔  " + (praise or "Completed!")))
        if self.progress.all_done():
            self._chapter_finished()
            return True
        return True

    def _print_chapter_concept_if_needed(self):
        pass

    def _redirect_output(self):
        class _Ctx:
            def __enter__(self_): return self_
            def __exit__(self_, *_): return False
        return _Ctx()

    # -- main loop --------------------------------------------------------------

    def run(self):
        self.finished = False
        while not self.finished:
            self._print_prompt()
            try:
                line = self._input()
            except (EOFError, KeyboardInterrupt):
                print("")
                self._save()
                return
            line = line or ""
            line = line.strip()
            if not line:
                continue
            self.handle_line(line)

    def handle_line(self, line: str):
        try:
            argv = shlex.split(line)
        except ValueError:
            argv = line.split()
        if not argv:
            return
        cmd = argv[0]
        if cmd in ("quit", "exit", "clear", "help", "hint", "?", "status", "objectives", "inventory", "start"):
            self._handle_game_command(cmd, argv[1:])
            self.finished = self.finished if hasattr(self, "finished") else self.finished
            return
        # The coworker "pushes" a commit to the remote right before the first push.
        if cmd == "git" and argv[1:2] == ["push"] and self.state.pending_remote_update:
            self.state.inject_pending_remote_update()
        output, kind = run_command(self.state, line)
        if output.strip():
            colorized = output
            if kind == "git" and (output.startswith("fatal") or "error:" in output or output.startswith("bash")):
                colorized = c.red(output)
            print(colorized, end="" if colorized.endswith("\n") else "\n")
        self._evaluate(line, output)


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
