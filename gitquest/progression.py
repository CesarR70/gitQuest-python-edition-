"""Level progression management."""

from __future__ import annotations

from typing import List, Optional

from .levels.base import Chapter, EvalContext, Objective


def load_chapters() -> List[Chapter]:
    from .levels import chapter_01, chapter_02, chapter_03, chapter_04
    from .levels import chapter_05, chapter_06, chapter_07, chapter_08
    from .levels import chapter_09, chapter_10
    return [
        chapter_01.CHAPTER,
        chapter_02.CHAPTER,
        chapter_03.CHAPTER,
        chapter_04.CHAPTER,
        chapter_05.CHAPTER,
        chapter_06.CHAPTER,
        chapter_07.CHAPTER,
        chapter_08.CHAPTER,
        chapter_09.CHAPTER,
        chapter_10.CHAPTER,
    ]


class Progression:
    def __init__(self, state, chapters: List[Chapter], chapter_index: int = 0,
                 completed_ids: Optional[List[str]] = None):
        self.state = state
        self.chapters = chapters
        self.chapter_index = chapter_index
        self.completed_ids: List[str] = list(completed_ids or [])
        self.hints_used = 0
        self.hints_used_for_current = 0
        self.score = 0
        self.objectives_completed_total = 0

    @property
    def chapter(self) -> Chapter:
        return self.chapters[self.chapter_index]

    def start(self) -> None:
        self.state.reset_workspace()
        chapter = self.chapter
        chapter.setup(self.state)

    def current_objective(self) -> Optional[Objective]:
        return self.chapter.current_objective(self.completed_ids)

    def evaluation_context(self, command: str, output: str) -> EvalContext:
        return EvalContext(self.state, command, output)

    def evaluate_and_complete(self, command: str, output: str):
        """Returns (completed_objective, success_text) or (None, None)."""
        objective = self.current_objective()
        if objective is None or objective.check is None:
            return None, None
        ctx = self.evaluation_context(command, output)
        try:
            if objective.check(ctx):
                self.completed_ids.append(objective.id)
                self.objectives_completed_total += 1
                self.score += 10
                self.hints_used_for_current = 0
                return objective, objective.success_text or ""
        except Exception:
            pass
        return None, None

    def hints(self) -> str:
        objective = self.current_objective()
        if objective is None:
            return "No more objectives. Take a well-deserved break."
        hint_list = objective.hints or []
        if not hint_list:
            return "No hints for this objective."
        idx = self.hints_used_for_current
        if idx >= len(hint_list):
            idx = len(hint_list) - 1
        self.hints_used += 1
        self.hints_used_for_current += 1
        return f"Hint [{idx + 1}/{len(hint_list)}]: {hint_list[idx]}"

    def all_done(self) -> bool:
        return self.chapter.all_done(self.completed_ids)

    def next_chapter(self) -> bool:
        if self.chapter_index >= len(self.chapters) - 1:
            return False
        self.chapter_index += 1
        self.completed_ids = []
        self.hints_used_for_current = 0
        return True

    def to_dict(self) -> dict:
        return {
            "chapter_index": self.chapter_index,
            "completed_ids": list(self.completed_ids),
            "hints_used": self.hints_used,
            "score": self.score,
            "objectives_completed_total": self.objectives_completed_total,
        }

    def load_from_dict(self, data: dict) -> None:
        self.chapter_index = data.get("chapter_index", 0)
        self.completed_ids = list(data.get("completed_ids", []))
        self.hints_used = data.get("hints_used", 0)
        self.score = data.get("score", 0)
        self.objectives_completed_total = data.get("objectives_completed_total", 0)
