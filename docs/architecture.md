# Architecture

How the template works now. The reasons are in [decisions](decisions/README.md).

## Overview

```mermaid
flowchart LR
    subgraph repo["This repository"]
        questions["copier.yml<br/>questions"]
        template["template/<br/>files for projects"]
        includes["includes/<br/>shared text"]
        tests["tests/"]
    end
    questions --> copier["Copier"]
    template --> copier
    includes --> copier
    copier --> project["Generated project"]
    tests -->|"generate and check<br/>10 combinations"| copier
```

| Part | Purpose |
|---|---|
| `copier.yml` | The questions, the short names for conditions, and which files an update leaves alone |
| `template/` | Everything that can end up in a project |
| `includes/versions.jinja` | Versions and commits of workflow actions and hooks, in one place |
| `includes/skills/` | The text of each skill. Both skill folders in a project are filled from here. |
| `tests/test_render.py` | The right files, valid and clean, for all combinations |
| `tests/test_update.py` | Updates keep own work and merge the rest |
| `tests/test_checks.py` | Each generated project passes its own checks |

## How a file is chosen

A condition in the file name decides whether a project gets the file. `{% if python %}pyproject.toml{% endif %}`
gives `pyproject.toml` in a Python project and nothing elsewhere. Names ending in `.jinja` are filled in first,
and lose that ending.

```mermaid
flowchart TD
    file["File in template/"] --> condition{"Condition in the name?"}
    condition -->|"no"| all["Goes to every project"]
    condition -->|"yes"| match{"True for these answers?"}
    match -->|"no"| skip["Left out"]
    match -->|"yes"| some["Goes to this project"]
    all --> jinja{"Ends in .jinja?"}
    some --> jinja
    jinja -->|"yes"| fill["Filled in with the answers"]
    jinja -->|"no"| copy["Copied as it is"]
```

## How an update works

```mermaid
sequenceDiagram
    actor user as You
    participant copier as Copier
    participant repo as This repository
    participant project as Your project
    user->>copier: copier update
    copier->>project: read .copier-answers.yml
    copier->>repo: get the old and the newest version
    copier->>copier: leave out files that belong to the project
    copier->>project: merge the differences
    copier-->>user: changed files, with conflicts marked
```

## How agents find the rules

```mermaid
flowchart LR
    claude["Claude Code"] --> claudemd["CLAUDE.md"] --> agents["AGENTS.md"]
    codex["Codex"] --> agents
    gemini["Gemini CLI"] --> settings[".gemini/settings.json"] --> agents
    antigravity["Antigravity CLI"] --> agents
```
