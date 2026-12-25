"""Persistent save/load functionality.

State is stored as a JSON file in ``saves/`` so the player can quit and
resume later. Score/hint tracking and the current chapter are saved on
chapter completion and on quit.
"""

from __future__ import annotations

import json
from pathlib import Path

SAVE_FILE = Path(__file__).resolve().parent.parent / "saves" / "save.json"

DEFAULT_SAVE = {
    "version": 1,
    "chapter_index": 0,
    "completed_ids": [],
    "hints_used": 0,
    "score": 0,
    "objectives_completed_total": 0,
    "finished": False,
}


def save_to(path, data: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    tmp.replace(path)


def load_from(path) -> dict | None:
    path = Path(path)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    merged = dict(DEFAULT_SAVE)
    merged.update(data)
    return merged


def reset_save(path) -> None:
    path = Path(path)
    if path.exists():
        path.unlink()
