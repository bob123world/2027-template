# Agent instructions

Rules for every AI agent and person working on this template. `CLAUDE.md` and `.gemini/settings.json` point to
this file.

## Project

A public [Copier](https://copier.readthedocs.io/) template. Read [docs/architecture.md](docs/architecture.md)
before changing how it works, and [CONTRIBUTING.md](CONTRIBUTING.md) for the steps.

Do not confuse the two sets of files: this `AGENTS.md` is for the template itself, and
`template/AGENTS.md.jinja` ends up in generated projects.

## Commands

| Command | Use |
|---|---|
| `just check` | Must pass before a change is done |
| `just test-projects` | Also run this after changing tools, hooks, CI or starter code |
| `just try python light` | Generate one project in `tmp/` and look at the result |

## Conventions

- Test first: change the expected result in `tests/`, see it fail, then change the template.
- Keep the template free of Copier tasks, migrations and extensions, so nobody needs `--trust`.
- Keep paths in `template/` under 110 characters. Windows has a limit of 260, including the folder.
- A `justfile` line is one plain command that works in PowerShell and in `sh`.
- This repository is public. Never add names, e-mail addresses, private paths or real data.
- Write plainly and briefly. Starter documents hold a short prompt per section, no filler text.
- Commit messages follow Conventional Commits.

## Documents

| When | Update |
|---|---|
| The structure or the way it works changes | `docs/architecture.md` |
| A choice is made that is costly to change | a new file in `docs/decisions/` |
| Something is assumed, proven or disproven | `docs/assumptions.md` |
| A user of the template would notice the change | `CHANGELOG.md` and `README.md` |

Ask before you push, tag or publish anything.
