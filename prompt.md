# Project: gitQuest
## An Interactive Terminal-Based Git Learning Adventure

You are an experienced Python developer, game designer, and technical educator. Your task is to design and develop an interactive, text-based educational game called **gitQuest**.

The game should teach players how to use Git through an entertaining, scenario-driven experience that takes place entirely inside a simulated Linux terminal.

The goal is to create something that feels like a combination of a classic text adventure, a realistic Linux workstation, and an interactive Git tutorial.

Do not build a conventional tutorial that simply presents information followed by quizzes. Instead, teach Git through practical problems that the player must solve using actual Git command syntax.

---

# 1. Story and Setting

The player is a new employee at a fictional software development company.

There is just one problem: they exaggerated their technical abilities on their resume and claimed to be proficient with Git.

Unfortunately, they have absolutely no idea how Git works.

On their first day, they're handed a Debian Linux workstation, given access to the company's development environment, and expected to start contributing to projects.

The player must learn Git on the job without letting their coworkers discover that they lied on their resume.

### Narrator

The game features a persistent narrator who guides the player throughout the experience.

The narrator should have the following personality:

- Snarky, sarcastic, and occasionally condescending, but ultimately helpful.
- Has a dry sense of humor and enjoys making fun of the player's questionable career decisions.
- Provides clear, technically accurate explanations when introducing new Git concepts.
- Reacts dynamically to player mistakes, successful commands, and unexpected situations.
- Occasionally makes humorous observations about software development culture, corporate bureaucracy, developers, and workplace politics.
- Never becomes genuinely hostile or makes the learning experience frustrating.

Think of a senior developer who has been working in the industry for 20 years and has absolutely no patience for incompetence, but secretly enjoys mentoring new developers.

The narrator should be an integral part of the experience, not just a source of tutorial text.

Example dialogue:

"Welcome aboard! Management tells me you're already familiar with Git. That's fantastic. I assume they also told you where the fire exits are, because we're probably going to need those."

"Congratulations! You've successfully committed your changes. That's right, you just saved your work. Try not to get emotional."

"Well, that was interesting. You just attempted to push directly to the production branch. I'm going to pretend I didn't see that."

---

# 2. Technical Environment

The game runs entirely inside a terminal window.

The player should feel like they're interacting with an actual Debian Linux workstation at their new company.

The simulated workstation should have:

- A Debian-style terminal interface.
- A fictional username and hostname.
- A simulated home directory.
- A realistic directory structure.
- A mock software development project containing files and directories.
- A simulated Git repository with branches, commits, staged changes, and remotes.
- Realistic command-line feedback and error messages.

Example terminal:

```text
employee@dev-workstation:~/projects/acme-webapp$
```

The player should be able to interact with the simulated environment using Git commands.

The game should recognize commands such as:

```bash
git status
git init
git add .
git commit -m "Initial commit"
git log
git branch
git checkout
git switch
git merge
git pull
git push
```

The command interpreter should understand actual Git syntax, including common command variations and flags.

**Important:** The game must simulate Git behavior internally. Do not execute arbitrary shell commands or modify the player's actual filesystem.

The simulated terminal should respond with realistic Git output, including appropriate error messages when commands are incorrect.

---

# 3. Gameplay Mechanics

The game is organized into levels, with each level introducing a new Git concept.

Every level should follow a consistent educational structure:

### A. Narrative introduction

The narrator introduces a workplace situation that requires the player to use Git.

The scenario should feel like a realistic task assigned by a coworker, manager, or development team.

### B. Concept explanation

Before the player attempts the task, the narrator briefly explains the Git concept relevant to the situation.

Explanations should be accessible to someone who has never used Git before.

Avoid overwhelming the player with unnecessary technical jargon.

Use analogies when appropriate.

For example, explain commits as snapshots of a project's history rather than simply saying they are saved changes.

### C. Interactive challenge

The player is presented with a task that must be completed by entering one or more Git commands.

The game should evaluate the player's commands against the expected repository state.

Players should not be required to enter one exact command if multiple valid approaches exist.

For example, recognize both:

```bash
git checkout -b feature/login
```

and:

```bash
git switch -c feature/login
```

when appropriate.

### D. Feedback and hints

If the player enters an incorrect command:

- Explain why the command failed.
- Provide realistic terminal output where appropriate.
- Allow the player to try again.
- Offer optional hints.
- Avoid immediately revealing the correct answer.

Hints should become progressively more explicit.

For example:

1. General hint about the Git concept.
2. Hint about the command or syntax required.
3. Show the relevant command structure.
4. Reveal the complete solution if requested.

### E. Level completion

Once the player successfully completes the objective:

- The narrator acknowledges the accomplishment.
- Explain what happened behind the scenes.
- Reinforce the Git concept.
- Introduce the next workplace scenario.

Maintain a sense of progression and accomplishment.

---

# 4. Curriculum and Level Progression

Design a structured curriculum that progresses from absolute beginner to competent everyday Git user.

The following is the suggested progression. You may reorganize or expand it if doing so creates a better learning experience.

## Chapter 1: Welcome to the Company

**Objective:** Understand what Git is and why developers use it.

Topics:
- What is version control?
- What problems does Git solve?
- Difference between Git and GitHub.
- What is a repository?
- Basic terminal navigation.

Challenges:
- Navigate the simulated filesystem.
- Locate the company's development project.
- Identify the project directory.

## Chapter 2: Your First Repository

**Objective:** Understand how Git tracks project history.

Topics:
- `git init`
- `git status`
- The `.git` directory.
- Working directory.
- Git repository initialization.

Challenges:
- Initialize a repository.
- Inspect its status.
- Understand what Git is currently tracking.

## Chapter 3: Saving Your Work

**Objective:** Understand the Git staging and commit process.

Topics:
- Working directory.
- Staging area (index).
- `git add`
- `git commit`
- Commit messages.
- `git status`

Challenges:
- Modify a project file.
- Stage individual files.
- Stage multiple files.
- Create a commit.
- Understand the difference between staged and unstaged changes.

## Chapter 4: Your Project's History

**Objective:** Learn how to inspect previous work.

Topics:
- `git log`
- `git show`
- `git diff`
- Commit hashes.
- Commit history.
- HEAD.

Challenges:
- Inspect previous commits.
- Compare changes.
- Identify who modified a particular file.
- Determine what changed between two commits.

## Chapter 5: Working With Branches

**Objective:** Understand why developers use branches.

Topics:
- What is a branch?
- `git branch`
- `git switch`
- `git checkout`
- Creating branches.
- HEAD and branch pointers.

Challenges:
- Create a feature branch.
- Switch between branches.
- Verify the current branch.
- Make changes without affecting the main branch.

## Chapter 6: Bringing Changes Together

**Objective:** Understand merging.

Topics:
- `git merge`
- Fast-forward merges.
- Three-way merges.
- Merge commits.
- Merge conflicts.

Challenges:
- Merge a feature branch into main.
- Encounter a simulated merge conflict.
- Inspect the conflicting files.
- Resolve the conflict.
- Complete the merge.

## Chapter 7: Working With Remote Repositories

**Objective:** Understand how Git works across multiple computers and developers.

Topics:
- Local versus remote repositories.
- `git remote`
- `git clone`
- `git fetch`
- `git pull`
- `git push`
- Origin and upstream.

Challenges:
- Clone a company repository.
- Inspect configured remotes.
- Fetch remote changes.
- Pull updates.
- Push local commits.
- Understand why a push might be rejected.

## Chapter 8: When Things Go Wrong

**Objective:** Learn how to recover from common mistakes.

Topics:
- `git restore`
- `git reset`
- `git revert`
- `git stash`
- Detached HEAD.
- Undoing staged changes.
- Recovering from accidental modifications.

Challenges:
- Accidentally modify the wrong file.
- Unstage a file.
- Discard an unwanted modification.
- Temporarily stash unfinished work.
- Revert an incorrect commit.
- Recover from a simulated Git mistake.

Make sure to clearly explain the differences between destructive and non-destructive recovery operations.

## Chapter 9: Working With Other Developers

**Objective:** Understand collaborative Git workflows.

Topics:
- Feature branch workflow.
- Pull requests (explain the concept, even if not fully implemented).
- Code reviews.
- Upstream changes.
- Rebasing.
- `git rebase`
- `git cherry-pick`

Challenges:
- Incorporate another developer's changes.
- Rebase a feature branch.
- Resolve a rebase conflict.
- Cherry-pick a specific commit.

## Chapter 10: You're Almost a Developer Now

**Objective:** Apply everything learned in a realistic workplace scenario.

The player receives a larger assignment involving multiple Git operations.

They must:
- Inspect the repository.
- Create a feature branch.
- Modify files.
- Stage and commit changes.
- Incorporate upstream changes.
- Resolve a conflict.
- Push their completed work.

The final chapter should combine previously learned concepts rather than introducing several new ones.

End the game with a humorous performance review from the narrator.

The player should finally be able to claim that they actually know Git.

---

# 5. Game Design Requirements

### Realistic Git Simulation

The simulated Git environment should maintain an internal representation of:

- Files and their contents.
- Working directory changes.
- Staging area.
- Commit history.
- Branches.
- HEAD.
- Remote repositories.
- Merge state.
- Conflict state.

Commands must modify this internal state appropriately.

The game should not simply check whether the player entered a predetermined command. It should evaluate whether the resulting repository state satisfies the objective.

### Command Interpreter

Implement a command parser that recognizes Git commands and common arguments.

Support:
- Multiple valid command variations.
- Common Git flags.
- Quoted commit messages.
- Invalid command handling.
- Realistic error messages.

Where practical, accept commands in a way that resembles actual Git behavior.

### Help System

The player should have access to useful commands at any time:

```text
help
hint
status
objectives
inventory
quit
```

The help system should explain game-specific commands separately from Git commands.

### Progression and Save System

Implement:
- Level progression.
- Completed objective tracking.
- Optional scoring.
- Hint usage tracking.
- Persistent save/load functionality.

Save the game using a local JSON file.

The player should be able to exit the game and resume later.

### Difficulty

Introduce concepts gradually.

Do not assume prior knowledge of Git, Linux, programming, or software development.

The early levels should be very forgiving. Later levels should challenge the player to combine concepts without explicitly telling them which command to use.

---

# 6. Technical Implementation

Python is the preferred implementation language.

Favor Python's standard library wherever possible.

Potential modules:

- `cmd` for the interactive command interpreter.
- `shlex` for parsing commands and quoted arguments.
- `json` for saving game progress.
- `pathlib` for filesystem abstractions.
- `dataclasses` for repository and commit representations.
- `textwrap` for terminal dialogue formatting.
- `colorama` or ANSI escape sequences for optional terminal colors.

Organize the application into logical modules rather than placing the entire game in one enormous Python file.

Suggested architecture:

```text
gitquest/
├── main.py
├── engine/
│   ├── terminal.py
│   ├── command_parser.py
│   ├── repository.py
│   ├── commits.py
│   ├── branches.py
│   └── save_manager.py
├── game/
│   ├── narrator.py
│   ├── progression.py
│   ├── scoring.py
│   └── levels/
│       ├── chapter_01.py
│       ├── chapter_02.py
│       └── ...
├── assets/
│   └── scenarios/
└── saves/
```

This is a suggested structure, not a mandatory one. Adjust it where a different architecture would be cleaner.

Prioritize maintainability, extensibility, and separation of concerns.

The game should be easy to expand with additional levels and Git concepts without requiring substantial changes to the underlying engine.

---

# 7. User Experience

The game should look and feel like a classic Linux terminal application.

Consider implementing:

- A startup splash screen.
- ASCII art logo for gitQuest.
- A brief introduction to the story.
- Colored terminal output.
- Distinct formatting for narrator dialogue, terminal output, and objectives.
- A simulated Debian shell prompt.
- Subtle humor in terminal error messages.
- A level completion screen.
- A final graduation/performance review.

Avoid excessive animations or unnecessary terminal effects. The priority is readability and a responsive experience.

The game must work in a standard Debian/Linux terminal and should also be reasonably compatible with macOS Terminal.

---

# 8. Development Approach

Before implementing the entire game, develop a clear technical plan.

First:
1. Explain the proposed architecture.
2. Define the internal Git repository data model.
3. Explain how command parsing and command evaluation will work.
4. Identify how levels will define their scenarios and success conditions.
5. Identify any limitations of simulating Git behavior.

Then implement the project incrementally.

Recommended development order:

1. Core terminal interface.
2. Simulated filesystem.
3. Git repository data model.
4. Basic Git command implementation.
5. Level progression and objective evaluation.
6. Narrator and dialogue system.
7. Save/load functionality.
8. Remaining Git commands and advanced scenarios.
9. Testing and polish.

Include unit tests for the Git simulation engine, especially commits, branches, merges, conflicts, and recovery operations.

Do not attempt to implement every Git feature in the first iteration. Build a reliable foundation and expand it incrementally.

---

# 9. Important Design Philosophy

The most important goal is educational value.

The player should finish gitQuest with a practical understanding of how Git works and the confidence to use it in an actual development environment.

Do not turn the game into a command memorization exercise.

Teach the underlying concepts, explain why commands are used, and create realistic situations where the player must reason about the state of their repository.

The narrator should make the experience entertaining, but the technical explanations must remain accurate.

**A player who completes this game should be able to navigate a real Git workflow, understand what their commands are doing, recognize common mistakes, and recover from them.**

Begin by presenting your proposed architecture and implementation plan. Do not immediately dump the entire codebase in one response.
