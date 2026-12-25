"""Chapter/Objective data shapes for the curriculum."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional


@dataclass
class EvalContext:
    """Everything an objective's `check` is allowed to see."""

    state: object   # GameState
    last_command: str
    last_output: str

    def ran_command(self, prefix: str) -> bool:
        return self.last_command.strip().lower().startswith(prefix.strip().lower())


@dataclass
class Objective:
    id: str
    text: str
    hints: List[str] = field(default_factory=list)
    check: Optional[Callable] = None       # (ctx) -> bool
    success_text: str = ""                 # narrator praise when this objective completes

    def mark_for_display(self) -> str:
        return self.text


@dataclass
class Chapter:
    id: str
    index: int
    title: str
    story: List[str] = field(default_factory=list)
    concept: List[str] = field(default_factory=list)
    objectives: List[Objective] = field(default_factory=list)
    setup: Callable[[object], None] = lambda state: None
    completion: List[str] = field(default_factory=list)
    # When set, the game injects a `coworker` commit into the remote repo just
    # before the player runs `git push`. Used for chapter 7's rejection.
    coworker_push: Optional[dict] = None

    def current_objective(self, completed: List[str]) -> Optional[Objective]:
        done = set(completed)
        for obj in self.objectives:
            if obj.id not in done:
                return obj
        return None

    def completed_count(self, completed: List[str]) -> int:
        done = set(completed)
        return sum(1 for obj in self.objectives if obj.id in done)

    def all_done(self, completed: List[str]) -> bool:
        return self.completed_count(completed) == len(self.objectives)
