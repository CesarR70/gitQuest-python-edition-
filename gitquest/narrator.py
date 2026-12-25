"""The gitQuest narrator.

A 20-year senior developer who is unimpressed with the player's technical
background but secretly enjoys mentoring new developers. Output is plain
text; coloring happens in the terminal layer.
"""

from __future__ import annotations


def welcome_line() -> list[str]:
    return [
        "Welcome aboard! Management tells me you're already familiar with Git.",
        "That's fantastic. I assume they also told you where the fire exits are,",
        "because we're probably going to need those.",
        "",
        "Here's the deal, though: the company handed you a Debian workstation and",
        "expects you to contribute code. They don't expect you to know Git.",
        "By the end of the day, you will.",
    ]


def unknown_command(cmd: str) -> str:
    return (
        f"\"{cmd}\" is not a command I recognize. That's almost impressive."
        " Try `help` for things you can actually do, or use a real command."
    )


def not_a_git_command(line: str) -> str:
    return f"I have no idea what \"{line}\" means to a repository. Try git."


def success_line(text: str) -> str:
    return text


def chapter_success() -> str:
    return "A small step. Try not to get emotional about it."


def final_review(score: int, hints_used: int) -> list[str]:
    return [
        "",
        "===============================================",
        "  PERFORMANCE REVIEW",
        "===============================================",
        "",
        f"  Final score:      {score} points",
        f"  Hints used:       {hints_used}",
        "",
        f"  {'Outstanding' if hints_used <= 5 else 'Perfectly adequate'} !",
        "",
        "You learned to initialize repositories, commit changes, branch,",
        "merge, resolve conflicts, revert, rebase and push. In a real",
        "company, that's roughly a month's worth of first-year training.",
        "You did it in an afternoon.",
        "",
        "Now go push that code already, or HR is going to have questions.",
        "Honestly? Relax. Nobody's going to notice that you didn't know what",
        "`git init` does before lunch.",
    ]


def level_complete(chapter_title: str) -> list[str]:
    return [
        "",
        "  ── Chapter complete: " + chapter_title + " ──",
        "",
    ]
