"""Chapter 1: Welcome to the Company"""

from __future__ import annotations

from gitquest.levels.base import Chapter, EvalContext, Objective
from gitquest.filesystem import normpath


def _setup(state) -> None:
    # The workstation is fresh: home directory contains the acme-webapp project.
    state.cwd = normpath("/home/" + state.username)


def _ch1_cd(ctx: EvalContext) -> bool:
    return ctx.state.cwd == normpath("/home/" + ctx.state.username + "/projects/acme-webapp")


def _ch1_readme(ctx: EvalContext) -> bool:
    repo = ctx.state.repo_at()
    content = ctx.state.fs.read_file(
        normpath("/home/" + ctx.state.username + "/projects/acme-webapp/README.md")
    )
    return "acme-webapp" in content


CHAPTER = Chapter(
    id="chapter-1",
    index=1,
    title="Welcome to the Company",
    story=[
        "So. Congratulations. You exist, in your current capacity, at this company.",
        "Your resume claimed you were \"Git-fluent\". Let's find out what that means.",
        "",
        "First, we'll just get you situated. Take a look at the workstation.",
        "Type `ls` to see what's here, and `cd` to get to the project.",
    ],
    concept=[
        "A bit of background, since you clearly need it:",
        "",
        "  • A \"repository\" (repo) is a folder that tracks its own history.",
        "  • Git is the tool that manages that history, like a diary for code.",
        "  • Every commit in a repo is a snapshot of the project at one moment.",
        "",
        "You're about to work in one of those repos. Find it first.",
    ],
    setup=_setup,
    objectives=[
        Objective(
            id="ch1-cd",
            text="Navigate to the acme-webapp project directory.",
            hints=[
                "Use the `ls` command to look around your home directory.",
                "The projects live under `~/projects`. Try `cd ~/projects`.",
                "Use `cd ~/projects/acme-webapp` to get into the project.",
                "Type:  cd ~/projects/acme-webapp",
            ],
            check=_ch1_cd,
            success_text="Alright. The project directory is where your mess starts.",
        ),
        Objective(
            id="ch1-readme",
            text="Read the README and figure out what this project is for.",
            hints=[
                "Any file can be read with `cat`. Try `cat README.md`.",
                "The README lives in the current directory. Use `cat README.md`.",
                "Read the file with:  cat README.md",
                "Type:  cat README.md",
            ],
            check=_ch1_readme,
            success_text="It's a web application under development. Exciting stuff.",
        ),
    ],
    completion=[
        "Not too bad. You found the project. That took nerves of steel.",
        "Now we can talk about version control, which is basically the entire",
        "reason this project has any organized history at all.",
    ],
)
