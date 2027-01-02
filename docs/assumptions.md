# Assumptions

What was assumed while designing this template. When one turns out to be wrong, change its status and update
the design or add a decision record.

**Status:** *confirmed* by the owner, *checked* against official documentation, *tested* in this repository, or
*open*.

## Decided by the owner

| # | Decision | Status |
|---|---|---|
| D1 | Projects are a broad mix: a common base with types for code, infrastructure and non-code | confirmed |
| D2 | Infrastructure means Docker Compose services and PowerShell/Bash scripts | confirmed |
| D3 | Each project chooses light or full checks | confirmed |
| D4 | Agents get shared rules, a few shared skills and a short list of approved commands | confirmed |
| D5 | Every project starts with architecture, decisions, assumptions and plan documents | confirmed |
| D6 | One template folder with conditions, instead of a folder or repository per type | confirmed |

## About the projects

| # | Assumption | Why | If wrong | Status |
|---|---|---|---|---|
| A1 | Code projects are mostly Python, sometimes TypeScript | These are the languages in the owner's existing repositories | Add a type | open |
| A2 | One person maintains each project, with AI agents helping | No sign of team workflows | Add review rules, CODEOWNERS and issue templates | open |
| A3 | Projects are hosted on GitHub and use GitHub Actions | The template is on GitHub | Add a CI choice | open |
| A4 | Work happens on Windows, while CI and servers run Linux | The development machine runs Windows 11 | Simplify the commands and tests | open |
| A5 | Documentation and code are in English | The template is public | Add a language question | open |
| A6 | Non-code projects may hold personal data | Such projects often contain exports and bills | `data/private/` can be removed | open |

## About the design

| # | Assumption | Why | If wrong | Status |
|---|---|---|---|---|
| A7 | The template can change from GPL-3.0 to MIT | The owner is the only contributor so far | Keep GPL-3.0 and state what it means for generated projects | confirmed |
| A8 | Generated projects default to MIT and light checks | Smallest starting point | Change the defaults in `copier.yml` | open |
| A9 | `just` replaces `make` | `make` is not installed on the development machine; `just` works on Windows and Linux | Swap the command runner; command names stay the same | open |
| A10 | Python 3.14 rather than 3.15 | 3.15 came out in October 2026, and some packages may lag behind | Raise the version | open |
| A11 | pyright rather than ty | The owner already uses pyright; ty is a newer alternative | Swap the type checker | open |
| A12 | Mermaid inside Markdown is enough, without rendered image files | GitHub displays Mermaid directly | Add a rendering step | open |
| A13 | Installing uv first is acceptable for every type | uv provides Copier, `just` and pre-commit with one tool | Document other install methods | open |

## About the tools

Checked on 2026-12-30. These change quickly, so check them again before each template release.

| # | Assumption | If wrong | Status |
|---|---|---|---|
| A14 | Gemini CLI only works with enterprise licences and paid API keys since 18 June 2026; other users moved to Antigravity CLI | Drop or simplify one of the two | [checked](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) |
| A15 | Claude Code reads `AGENTS.md` through an import in `CLAUDE.md`, also in older versions | Rely on its built-in support, available since 2.1.277 | [checked](https://code.claude.com/docs/en/memory) |
| A16 | Codex, Gemini CLI and Antigravity read skills from `.agents/skills/`; Claude Code reads `.claude/skills/` | Remove one of the two copies | checked: [Codex](https://learn.chatgpt.com/docs/build-skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Antigravity](https://antigravity.google/docs/skills/), [Claude Code](https://code.claude.com/docs/en/skills) |
| A17 | A repository cannot pre-approve commands for Gemini CLI or Antigravity | Add the files once they are supported | Gemini CLI [checked](https://geminicli.com/docs/reference/policy-engine/) for policy files; Antigravity open, because its documentation names no such file |
| A18 | Codex reads approved commands from `.codex/rules/` in trusted projects; the feature is experimental | Remove the file | [checked](https://learn.chatgpt.com/codex/agent-configuration/rules) |
| A19 | Calendar tags such as `2027.1.0` work with `copier update` | Switch to another numbering | tested in `tests/test_update.py` |
| A20 | Copier leaves a deleted starter file away when `_exclude` skips it during updates | Deleted files come back | tested in `tests/test_update.py` |
| A21 | uv 0.9 or newer is needed, because older versions only offer a test version of Python 3.14 | Lower `required-version` in the Python project | tested: uv 0.8.22 only lists 3.14.0rc3 |
| A22 | `uv audit` can replace pip-audit, although uv still calls it experimental. Full Python projects need uv 0.14 or newer for it | Go back to pip-audit, which does not work behind an antivirus program that inspects secure connections | tested with uv 0.14.0 |
| A23 | Programs that pre-commit builds on the computer can be held by an antivirus program | Put the hooks back, see [decision 0005](decisions/0005-no-checks-that-antivirus-programs-block.md) | tested on Windows with Norton |
| A24 | The image scan needs the computer's trusted certificates when an antivirus program inspects secure connections | Remove that part of `tools/scan_images.py` | tested on Windows with Norton |
| A25 | The PowerShell lint needs PowerShell 7.4.6 or newer on Linux and macOS | Pin an older PSScriptAnalyzer | tested: fails on 7.4.2, works on 7.5.0 |
| A26 | The Bash and PowerShell tests of a scripts project work on Linux | Fix the examples | tested in Linux containers, not yet on GitHub |
| A27 | The workflows in `.github/workflows/` run on GitHub | Fix the workflow | open: only checked with zizmor, never run |
| A28 | CVE-2026-4738 in zlib does not affect the Caddy example, because Caddy does not use zlib. The image scan leaves it out | Remove the exception from `tools/grype.yaml` | tested on 2027-01-02: Caddy loads no libraries, only curl and the package manager need zlib |
