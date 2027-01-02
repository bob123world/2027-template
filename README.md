# 2027 project template

Start a project with one command and a few questions. Each project gets Markdown documents with Mermaid
diagrams, automatic checks, a licence, and one set of rules that Claude Code, OpenAI Codex, Gemini CLI and
Antigravity CLI all follow. Later improvements to the template can be merged into existing projects.

```mermaid
flowchart LR
    you["You"] -->|"copier copy"| questions["A few questions"]
    questions --> project["New project"]
    template["This template"] --> project
    template -.->|"copier update"| project
```

## Start a project

Install [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.14 or
newer, then [just](https://just.systems/):

```shell
uv tool install rust-just
```

Create the project, and follow the steps Copier prints at the end:

```shell
uvx copier copy gh:bob123world/2027-template my-project
```

## Project types

| Type | You get | Also needed |
|---|---|---|
| Python | A small command with a test, using uv, Ruff and pytest | |
| TypeScript | A small command with a test, using pnpm, Biome and Vitest | Node 24 or newer, pnpm |
| Docker Compose | An example service with health check, backup and restore steps | Docker |
| Scripts | A PowerShell and a Bash example with a dry run and tests | Node for the Bash tests; on Linux also PowerShell 7.4.6 or newer |
| Non-code | Folders for notes, data and private data | |

| Checks | Contents |
|---|---|
| Light | Formatting, linting, tests, and a secret scan on GitHub |
| Full | Also type checks, security scans, workflow actions pinned to exact commits, update proposals from Dependabot, and a changelog |

TypeScript projects check types in light too. You can switch later:

```shell
uvx copier update --defaults --data checks=full
```

## Fill in your name once

Copier can remember answers that are always the same. Create its settings file:

- Windows: `%USERPROFILE%\AppData\Local\copier\settings.yml`
- Linux: `~/.config/copier/settings.yml`

```yaml
defaults:
  user_name: Your Name
```

## Update a project

Commit your work, then run this in the project folder:

```shell
uvx copier update
```

| Files | What happens |
|---|---|
| README, documents, notes, data, code, tests, scripts, `config/`, `compose.yaml`, `.env.example` | Nothing. They are yours from the start, and a starter file you deleted stays away. |
| `AGENTS.md`, skills, CI, `justfile` and tool settings | Your changes and the template's changes are merged. Conflicts are marked in the file. |

Copier may print "Make sure Git >= 2.24 is installed", even when your Git is newer. That message is harmless.

## AI agents

`AGENTS.md` holds the rules. Everything else points to it:

| | Rules | Skills | Commands that run without asking |
|---|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/skills/` | `.claude/settings.json` |
| Codex | `AGENTS.md` | `.agents/skills/` | `.codex/rules/`, after you trust the project |
| Gemini CLI | `.gemini/settings.json` | `.agents/skills/` | Only in your own settings, see below |
| Antigravity CLI | `AGENTS.md` | `.agents/skills/` | Only in your own settings, see below |

Three skills are included: `decision-record`, `update-architecture` and `finish-change`.

A project cannot approve commands for Gemini CLI or Antigravity. To stop them from asking about the checks,
add this to your own settings. It applies to all your projects.

Gemini CLI, in `~/.gemini/policies/checks.toml`:

```toml
[[rule]]
toolName = "run_shell_command"
commandPrefix = "just check"
decision = "allow"
priority = 100
```

Antigravity CLI, in `~/.gemini/antigravity-cli/settings.json`:

```json
{
  "permissions": {
    "allow": ["command(just check)"]
  }
}
```

## More about this template

- [Architecture](docs/architecture.md): how the template works
- [Decisions](docs/decisions/README.md): why it works that way
- [Assumptions](docs/assumptions.md): what was assumed, and what was checked
- [Contributing](CONTRIBUTING.md): how to change, test and release it
- [Design](docs/superpowers/specs/2026-12-30-2027-template-design.md): the approved design

## Licence

The template has the [MIT licence](LICENSE). Projects made with it are yours: you may use the generated files
under any licence, without mentioning this template.
