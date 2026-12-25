"""Lightweight ANSI-capable terminal output layer."""

from __future__ import annotations

import sys
from typing import Callable

from . import colors as c


class Terminal:
    def __init__(self, user: str = "rookie", host: str = "dev-workstation",
                 use_color: bool = True):
        self.user = user
        self.host = host
        self.use_color = use_color
        c.set_enabled(use_color)

    def prompt(self, cwd: str, in_home: bool = True) -> str:
        display = cwd
        if display.startswith("/home/" + self.user):
            display = "~" + display[len("/home/" + self.user):]
        return c.prompt_colored(self.user, self.host, display)

    def write(self, text: str = "") -> None:
        print(text, flush=True)

    def prompt_and_read(self, cwd: str, *,
                       prompter: Callable[[str], str] | None = None) -> str:
        prompt = self.prompt(cwd)
        sys.stdout.write(prompt if self.use_color else prompt.replace(c._RESET, ""))
        sys.stdout.flush()
        raw = input() if prompter is None else prompter(prompt)
        return raw.strip()

    def clear(self) -> None:
        if self.use_color:
            print("\033[2J\033[H", end="")
