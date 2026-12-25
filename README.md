# gitQuest — Python Edition

**A reimagining of the original Git-Quest game.**

**Learn Git while fighting a snarky senior developer named Nightmind.**

An interactive, scenario-driven, terminal-based Git learning game. You are
**Rookie**, hired at a company whose resume says you're Git-fluent.
Everything you need to actually use Git — repositories, commits, branches,
merges, conflict resolution, stash/restore/revert, pull/push — is here,
in a simulated Debian Linux workstation that never touches your real disk.

> "Minimal path to productive Git. Everything levels you up."

> **Note:** This is a re-imagining of the original
> [**Git-Quest**](https://github.com/CesarR70/Git-Quest) (a Bash-based Git
> learning game). The premise, the snarky senior-developer narrator and the
> "you lied on your resume" story are the same, but the implementation, the
> gameplay loop and the curriculum have been redesigned from the ground up
> in Python — see [Reimagining the original Git-Quest](#reimagining-the-original-git-quest) below.

---

## How it works

gitQuest is a complete little game, not a quiz viewer. Here is how it operates, end to end:

### The simulated workstation

The game renders a fake Debian workstation in memory:

- A fictional username (`rookie`) and hostname (`dev-workstation`).
- A simulated home directory (`/home/rookie`) containing a pre-seeded
  `acme-webapp` project (a `README.md` and a `src/main.py`).
- Fully in-memory POSIX-ish file tree — no real files are read, written, or created.

The prompt looks like a real shell:

```text
rookie@dev-workstation:~/projects/acme-webapp$
```

### The simulated Git engine

A real, in-memory Git engine (`gitquest/repository.py`) models:

- repositories, commits, branches and HEAD,
- the staging area (index),
- working-tree changes,
- merges, rebases and cherry-picks **with actual conflict detection**
  (conflict markers are written into the working tree and must be resolved
  by hand),
- stashes (saved working-tree changes, tracked per branch),
- simulated remotes (`origin`), which emulate `git clone`, `git push`
  (including non-fast-forward rejections), `git fetch`, and `git pull`.

Commands are evaluated against the **resulting repository state**, not against
the exact string you typed — so both `git checkout -b x` and `git switch -c x`
work, and alternative valid solutions are accepted (e.g. staging with
`git add .` vs `git add README.md`).

### The game loop

1. The splash screen prints the story and the narrator's welcome.
2. Each chapter presents a workplace scenario, a plain-language explanation of
   the Git concept, then a series of objectives.
3. You type real git/shell commands. Every command is dispatched to the
   parser/engine and the output is printed back to you.
4. After each command, the current objective's check runs. When it passes, the
   narrator praises you (10 points per objective) and the next objective appears.
5. If you get stuck, type `hint` — hints get progressively more explicit
   (up to 4 per objective).
6. When a chapter's objectives are all complete, you get a completion screen
   and the next chapter starts. After Chapter 10 you get the narrator's
   performance review.

**Scoring:** 10 points per objective, 38 objectives in total. Hints reduce
your hint-efficiency and are shown in the final review.

### Progress, saving and resuming

Progress is saved automatically after every chapter completion and on quit
(`quit`/`exit`), into `saves/save.json`. Run the game again and it resumes
where you stopped (an already-finished save starts a fresh game).
Tests can run against any save path; the default is `saves/save.json`.

### Commands you can type

Game commands — always available:

```text
help            All game commands and the git cheat sheet
hint            Get a hint for the current objective
status          Where you are in the curriculum
objectives      List all objectives in this chapter
inventory       Score, hints used, progress
clear           Clear the screen
quit            Save and exit (resume any time)
```

Git commands — your everyday tools:

```text
git status / init / add / commit / log / show / diff / branch / switch / checkout
git merge / remote / clone / fetch / pull / push / restore / reset / revert / stash
git rebase / cherry-pick
```

Shell-like commands:

```text
ls / cd / pwd / cat / mkdir / touch / rm / echo > / echo >>
```

### The narrator — Nightmind

A 20-year senior developer who is unimpressed with your resume but secretly
enjoys mentoring new developers. He reacts to mistakes, praises successes,
and keeps the experience funny without getting in the way of learning. He
arrives at the end of the game with an honest (exaggerated) performance review.

---

## Requirements

- **Python 3.11+** (built and tested with Python 3.15)
- **Zero external dependencies** — the Python standard library only.

No packages, no virtual environment, no `git` installation needed to run the
game. (You can, and should, use real `git` in the real world afterwards.)

## How to run it

### macOS

The repository includes **`gitQuest.command`**, a double-click launcher:

```sh
cd gitQuest
./gitQuest.command
```

Or simply **double-click `gitQuest.command`** in Finder — it opens Terminal,
`cd`s to the game directory and launches the game.

### Linux (and macOS, from a terminal)

```sh
cd gitQuest
python3 main.py
```

or equivalently:

```sh
python3 -m gitquest
```

`./gitQuest.command` also works from a Linux terminal (requires `bash` and `python3`).

### Windows

Install Python 3.11+ (https://www.python.org/downloads/), then from the
repository directory:

```text
python main.py
```

(or `py main.py` if you installed with the default `py` launcher).

**Note:** the `.command` launcher is macOS/bash-specific; it will not
launch on Windows command prompt/PowerShell. Windows support is via the
standard `python main.py` invocation.

## What you'll do: the 10 chapters

Each chapter has a workplace scenario, a plain-language concept explanation,
a set of objectives (all 38 total), and progressive hints (up to 4 per objective).

| # | Chapter | Educational purpose |
|---|---------|---------------------|
| 1 | **Welcome to the Company** | Get oriented in the simulated workstation; learn what a repository is and what Git is for (version control is like a diary for code); find and read the project's README. |
| 2 | **Your First Repository** | Learn what a repository is and how to initialize one (`git init`); understand `git status`, the `.git` directory, and what Git currently tracks. |
| 3 | **Saving Your Work** | Learn the staging/commit workflow: edit → `git add` → `git commit`. Understand the working directory, the staging area (index), and that commits are snapshots of the project. |
| 4 | **Your Project's History** | Learn to inspect history: `git log`, `git show`, `git diff`. Understand commit hashes, HEAD, and what changed between commits. |
| 5 | **Working With Branches** | Learn why and how to branch: `git switch -c` / `git checkout -b`, switching back with `git switch`, and that `main` stays clean while you work on a feature branch. |
| 6 | **Bringing Changes Together** | Learn to merge: `git merge`, seeing a real conflict, resolving a conflict by editing the file by hand (removing the conflict markers), then `git add` + `git commit`. |
| 7 | **Working With Remote Repositories** | Learn the remote workflow: `git clone`, `git remote -v`, committing locally, pushing to a shared server, surviving a non-fast-forward rejection, then `git pull` + `git push` to finish the job. |
| 8 | **When Things Go Wrong** | Learn recovery operations: `git restore`, `git restore --staged`, `git stash`, `git reset`/`git revert` — and the differences between destructive and non-destructive recovery. |
| 9 | **Working With Other Developers** | Learn collaborative workflows: `git fetch`, `git rebase` (with a real rebase conflict to resolve), and `git cherry-pick` to promote a single fix to `main`. |
| 10 | **You're Almost a Developer Now** | Put it all together: inspect the repo → branch → commit → pull upstream changes → resolve conflicts → push. End with the narrator's honest performance review. |

## Honest notes (the "simulation" part)

This is a game, not a real `git clone`. A few things are simplified on
purpose:

- Git operations work on an in-memory fake repository, not on disk. The
  filesystem never touches your real files.
- Conflicts are resolved by editing the file, not by parsing conflict
  markers — the game does require you to resolve them properly before a
  merge/rebase can finish (conflict markers are written in the working tree).
- Merge conflicts are simulated with file-level 3-way merges.
- `git stash` saves working-tree modifications (and tracks the branch).
  Untracked files are not stashezed.
- There is no `git push` to an actual remote — but the simulated remote
  remembers your work, so push/pull behavior (including "rejected"
  non-fast-forward pushes) works the way it does in real life.
- Scoring: 10 points per objective (38 objectives total). Hints reduce
  your hint-efficiency, and the score is shown at the end of the game.

## Running the tests

```sh
python3 -m unittest discover -s tests -v
```

You should see **16 tests pass** (14 engine unit tests for commits, branches,
merges, conflicts, rebase and recovery operations, plus an end-to-end
gameplay test that plays through all 10 chapters).

## Project structure

```text
gitquest/
  filesystem.py   In-memory POSIX-ish fake filesystem
  repository.py   In-memory git engine (commits, branches, merges, rebases, conflicts, stashes)
  commands.py     git + shell-like command parser & dispatcher
  progression.py  Chapter/objective evaluation & scoring
  levels/         10 chapters of scripted curriculum + hints (base.py, chapters 1–10)
  state.py        GameState (workspace + simulated remote server + coworker injection)
  game.py         Prompt loop, splash, output formatting
  narrator.py     The snarky senior developer (Nightmind)
  save_manager.py JSON save/load (saves/save.json)
  colors.py       ANSI color helpers (zero dependencies)
  terminal.py     ANSI-aware prompt (username@hostname:~/path)
tests/
  test_repository.py  Engine unit tests (14)
  test_gameplay.py    End-to-end gameplay test (all 10 chapters)
main.py               Entry point
gitQuest.command      Double-click launcher for macOS (bash)
```

## Reimagining the original Git-Quest

gitQuest is a **reimagining** of the original [**Git-Quest**](https://github.com/CesarR70/Git-Quest)
(https://github.com/CesarR70/Git-Quest), a Bash-based interactive Git learning game.
The story, the snarky senior-developer narrator and the overall premise are the same —
but the game has been redesigned from the ground up in Python. The differences:

| | Original Git-Quest (Bash) | gitQuest — Python Edition |
|--|---------------------------|--------------------------|
| **Language** | Bash | Python 3 (standard library only) |
| **Implementation** | Shell scripts with string-matching validation | Real in-memory Git engine with actual repository-state evaluation |
| **Curriculum** | 17 single-topic chapters | 10 multi-task chapters, 38 objectives total |
| **Git engine** | None (output is "fake") | Fully simulated in-memory repository, remote server, branches, merges, conflicts, rebases, cherry-picks, stashes, restore/reset/revert |
| **Remote workflow** | Not implemented | Simulated remote with `clone`, `push` (incl. non-fast-forward rejections), `fetch`, `pull`, plus a simulated coworker pushing to the remote mid-chapter |
| **Conflict resolution** | Hand-written per chapter | Genuine conflict markers in the working tree; resolution is manual and required |
| **Save/load** | Not implemented | JSON save/resume (`saves/save.json`), saved on quit and after each chapter |
| **Scoring / hints** | Hints only | 10 pts per objective (38), hint-efficiency tracking, final performance review |
| **Terminal** | Colored output via ANSI | ANSI-aware prompt (`rookie@dev-workstation:~/path`) with colored prompts and status output |
| **Tests** | None | 16 automated tests (engine units + end-to-end gameplay through all 10 chapters) |
| **Launcher** | `./git-quest.sh` | `gitQuest.command` (macOS double-click) + `python3 main.py` / `python3 -m gitquest` |

**What stayed the same:** the fictional "you lied on your resume" workplace,
the simulated Debian workstation vibe, the snarky senior developer as narrator,
and the goal of teaching real Git habits through a realistic, gamified workflow.

## License

[Apache License 2.0](LICENSE) — do with it what you like. Probably.
