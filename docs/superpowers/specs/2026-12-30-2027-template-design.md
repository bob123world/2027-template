# Design: 2027 project template

**Status:** approved on 2026-12-30 · **Date:** 2026-12-30 · **Assumptions:** [docs/assumptions.md](../../assumptions.md)

## Why

Starting a project should take one command and a few questions, whether it is code, infrastructure or
something without code. Every project should then look familiar to its owner and to any AI agent working
in it, and should be able to receive later improvements to the template.

## Goals

- One public repository, used through [Copier](https://copier.readthedocs.io/).
- The same project rules in Claude Code, OpenAI Codex, Gemini CLI and Antigravity CLI.
- Documentation in Markdown, with Mermaid diagrams inside the Markdown files.
- Existing projects can be updated with `copier update`.
- Assumptions are written down, both for this template and in every generated project.

## Non-goals for the first version

- Cloud infrastructure (OpenTofu), Ansible, deployment pipelines, web frameworks.
- Agent hooks and MCP connections.
- Combining types, such as Python with Docker Compose. The structure leaves room for it.
- A documentation website.
- GitHub's "Use this template" button. It would copy the template's own source, not a finished project.

## What would make this a failure

- A weekend project drowning in configuration files.
- Documents that go stale, because agents treat them as true.
- Personal data or secrets ending up in a public repository.

## Approaches considered

| Approach | Trade-off | Outcome |
|---|---|---|
| **A. One template folder with conditions** | One command, one place for shared changes; shared files contain conditions | **Chosen by the owner** |
| B. A complete folder per type | Easy to read; shared changes repeated in five folders | Rejected: types drift apart |
| C. Base repository plus add-on repositories | Clean split; two commands and an update per layer | Rejected: more work per project |

## How it works

```mermaid
flowchart LR
    Q["copier copy<br/>a few questions"] --> B["Base<br/>README, AGENTS.md, docs, CI, licence"]
    B --> T{"Project type"}
    T --> PY["Code: Python"]
    T --> TS["Code: TypeScript"]
    T --> DC["Infra: Docker Compose"]
    T --> SC["Infra: scripts"]
    T --> NC["Non-code"]
    PY --> P["Finished project"]
    TS --> P
    DC --> P
    SC --> P
    NC --> P
    P -. "copier update" .-> Q
```

### Questions Copier asks

| Question | Choices | Default |
|---|---|---|
| Project name | free text | none |
| Folder and package name | free text | derived from the project name |
| Description | one line | none |
| Type | Python, TypeScript, Docker Compose, scripts, non-code | Python |
| Checks | light, full | light |
| Licence | MIT, Apache-2.0, GPL-3.0, private | MIT |
| Author name | free text | `user_name` from the user's own Copier settings |

The template contains no personal defaults. Personal defaults belong in Copier's settings file on the
user's machine.

### Template repository

```text
2027-template/
├── copier.yml          questions and settings
├── template/           everything that ends up in a project
├── tests/              generates and checks all combinations
├── docs/               architecture, decisions, assumptions, this design
├── .github/workflows/  CI for the template itself
├── AGENTS.md, CLAUDE.md
├── README.md, CONTRIBUTING.md, CHANGELOG.md
└── LICENSE
```

### Generated project

```text
my-project/
├── README.md           what it is, how to start
├── AGENTS.md           the rules, for every agent
├── CLAUDE.md           one line that imports AGENTS.md
├── docs/
│   ├── architecture.md overview and one example flow, both in Mermaid
│   ├── decisions/      one short file per important choice
│   ├── assumptions.md  assumption, confidence, effect if wrong
│   └── plan.md         goal, steps, status
├── .agents/skills/     shared skills for Codex, Gemini CLI, Antigravity
├── .claude/            the same skills, plus approved commands
├── .codex/rules/       approved commands
├── .gemini/settings.json
├── .github/workflows/ci.yml
├── .pre-commit-config.yaml
├── justfile            not in non-code projects
├── .copier-answers.yml, LICENSE, .gitignore, .gitattributes, .editorconfig
└── files for the chosen type
```

### Project types and checks

"Light" covers formatting, linting, tests and a secret scan on GitHub. "Full" adds type checks, security scans,
workflow actions pinned to exact commits, Dependabot and a changelog.

| Type | Starter content | Light | Full adds |
|---|---|---|---|
| Python | Small Typer command with a test; uv; Python 3.14 | Ruff, pytest | pyright, uv audit, Ruff security rules |
| TypeScript | Small command with a test; pnpm; Node 26 LTS, 24 also works | Biome, Vitest, TypeScript compiler | pnpm audit |
| Docker Compose | One example service with health check, `.env.example`, backup and update notes | `docker compose config`, start-up test in CI | image vulnerability scan, images pinned by digest |
| Scripts | One PowerShell and one Bash example, each with a dry-run option | PSScriptAnalyzer, Pester, ShellCheck, Bats | nothing beyond the shared items |
| Non-code | `notes/`, `data/`, and `data/private/`, which Git ignores | Markdown lint | link check |

- Every type gets a Markdown lint, and Gitleaks for secret scanning. Gitleaks runs on GitHub, see
  [decision 0005](../../decisions/0005-no-checks-that-antivirus-programs-block.md).
- Every full project gets zizmor, which checks the workflow files.
- **Exception to the light/full split:** TypeScript runs the compiler in light too. Its test runner does not
  check types, so without this, type errors would go unnoticed.
- Non-code projects have no build tooling. Their checks run through pre-commit only.

### Commands

Code and infrastructure projects use the same command names in a `justfile`: `just setup`, `just fix`,
`just test` and `just check`. CI runs `just check`, so a local pass and a CI pass mean the same thing.
Recipes must work in Windows PowerShell and in a Linux shell, so each line is one plain command.

### AI agents

| | Claude Code | Codex | Gemini CLI | Antigravity CLI |
|---|---|---|---|---|
| Rules | `CLAUDE.md` imports `AGENTS.md` | `AGENTS.md` | `AGENTS.md`, set in `.gemini/settings.json` | `AGENTS.md` |
| Skills | `.claude/skills/` | `.agents/skills/` | `.agents/skills/` | `.agents/skills/` |
| Approved commands | `.claude/settings.json` | `.codex/rules/`, experimental, trusted projects only | not from the repository | not from the repository |

- **Rules** stay under about 150 lines: what the project is, its commands, conventions, and when to update
  which document. A marked section at the end is for project-specific rules.
- **Skills**, three to start with:
  - `decision-record`: write down a choice, its reason and its alternatives.
  - `update-architecture`: bring the architecture document and its diagrams in line with the project.
  - `finish-change`: run the checks, then update the plan, assumptions and changelog where needed.
- Skills are written to both folders from one source, because symbolic links are unreliable on Windows. A
  check fails when the two copies differ.
- **Approved commands** are limited to read-only Git commands and the project's own check commands. Gemini
  CLI's documentation says project-level policies currently have no effect, and Antigravity documents no
  repository file for this. The README explains how to set them per user.

### Updating a project

`copier update` merges template changes into a project. Versions are tags such as `2027.1.0`.

| Files | On update |
|---|---|
| README, `docs/`, notes, source code, tests, scripts, `compose.yaml` | Never touched, and not restored when deleted |
| AGENTS.md, skills, CI, justfile, tool configuration | Merged; conflicts are shown for the user to resolve |

Moving from light to full: `copier update --defaults --data checks=full`.

The template uses no Copier tasks, migrations or extensions, so it never needs the `--trust` flag. After
generation, Copier prints the remaining steps, such as `git init` and `just setup`.

### Licence

The template changes from GPL-3.0 to MIT, with a note that generated files may be used under any licence
without attribution. Otherwise the template's licence terms could follow into every project.

## Testing

For each of the 10 combinations of type and checks, automated tests:

1. generate the project and compare its file list with the expected one;
2. check that no template syntax is left behind and that JSON, YAML and TOML files are valid;
3. check that both skill folders are identical;
4. run the project's own checks.

Separate tests cover updating from the previous version and moving from light to full. CI runs on Linux and
Windows, with the combinations in parallel.

**Limit:** Codex, Gemini CLI and Antigravity are not installed on the development machine. Their files are
checked against the official documentation, not by running those tools.

## Left to the builder

- Exact tool versions, taken from the latest stable releases when building.
- The example service for Docker Compose and the image scanner.
- How the skills check is implemented, as long as it works for all five types on Windows and Linux.
- Wording of the starter documents. Keep them short, with a prompt per section instead of filler text.
