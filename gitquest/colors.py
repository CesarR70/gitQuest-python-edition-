"""ANSI color helpers for terminal output. Zero dependencies."""

from __future__ import annotations

_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"
_UNDERLINE = "\033[4m"

_FG = {
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "grey": "\033[90m",
    "bright_black": "\033[90m",
}

_BG = {
    "red": "\033[41m",
    "green": "\033[42m",
    "yellow": "\033[43m",
    "blue": "\033[44m",
    "magenta": "\033[45m",
    "cyan": "\033[46m",
    "white": "\033[47m",
}

_enabled = True


def set_enabled(flag: bool) -> None:
    global _enabled
    _enabled = bool(flag)


def _wrap(code: str, text: str) -> str:
    if not _enabled or not isinstance(code, str) or not code:
        return text
    if not isinstance(text, str):
        text = str(text)
    return f"{code}{text}{_RESET}"


def bold(text):  return _wrap(_BOLD, text)
def dim(text):   return _wrap(_DIM, text)
def underline(text): return _wrap(_UNDERLINE, text)


def color(name, text):
    return _wrap(_FG.get(name, ""), text)


def bg(name, text):
    return _wrap(_BG.get(name, ""), text)


def green(t):   return _wrap(_FG["green"], t)
def red(t):     return _wrap(_FG["red"], t)
def yellow(t):  return _wrap(_FG["yellow"], t)
def blue(t):    return _wrap(_FG["blue"], t)
def magenta(t): return _wrap(_FG["magenta"], t)
def cyan(t):    return _wrap(_FG["cyan"], t)
def grey(t):    return _wrap(_FG["grey"], t)
def white(t):   return _wrap(_FG["white"], t)
def bright_black(t): return _wrap(_FG["grey"], t)


def prompt_colored(user: str, host: str, path: str) -> str:
    return f"{cyan(user)}@{yellow(host)}{dim(':')}{green(path)}{_BOLD}$"


def clear():
    if _enabled:
        return "\033[2J\033[H"
    return ""
