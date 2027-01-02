# Copier Template Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** A Copier template that creates projects of five types, each with light or full checks.

**Architecture:** `copier.yml` asks the questions and renders `template/`. Files for one type or level have a
Jinja condition in their name. Text used more than once lives in `includes/`.

**Tech Stack:** Copier 9.19, pytest, uv, just, pre-commit, GitHub Actions.

**Spec:** [2026-12-30-2027-template-design.md](../specs/2026-12-30-2027-template-design.md)

## Global Constraints

- Answers: `project_type` is `python`, `typescript`, `compose`, `scripts` or `noncode`; `checks` is `light` or `full`.
- No Copier tasks, migrations or extensions, so `--trust` is never needed.
- No personal details in any file. The author's name comes from the `user_name` answer.
- Commands are `just setup`, `just fix`, `just test`, `just check`. Non-code projects have no `justfile`.
- Each `just` recipe line is one plain command that works in Windows PowerShell and in `sh`.
- All files use LF line endings, also when generated on Windows.
- Nothing is pushed or tagged on GitHub.

## Review Focus

1. A project name with quotes, accents or `&` still gives valid TOML, JSON and YAML.
2. A name that starts with a digit, such as "2027 budget", still gives a valid Python package name.
3. A project folder with a space in its path works.
4. Project rules added to `AGENTS.md` survive an update.
5. A starter document the user deleted does not come back on update.

## Tasks

To continue after an interruption: ticked steps are done and committed. `just test-projects` skips projects that
already passed.

### Task 1: Questions and shared base

**Files:** `copier.yml`, `includes/`, base files in `template/`, `tests/conftest.py`, `tests/test_render.py`

**Produces:** fixture `template_repo: Path` (a tagged copy of the working tree) and
`generate(template, dest, **answers) -> Path`, used by all later tests.

- [x] `test_expected_files`: the generated file list equals the expected set for each of the 10 combinations
- [x] `test_no_template_syntax_left`, `test_config_files_parse`, `test_skill_folders_are_identical`
- [x] `test_awkward_project_name` and `test_name_starting_with_digit` (Review Focus 1 and 2)
- [x] `test_line_endings`, `test_agent_files_point_to_shared_rules`, `test_licence_choices`
- [x] Run `pytest tests/test_render.py`, see it fail, add the base until the shared assertions pass, commit

### Task 2: Python and TypeScript

**Files:** `template/` files conditional on `python` and `typescript`

- [ ] `test_project_checks_pass[python-*]` and `[typescript-*]` in `tests/test_checks.py` run `just setup`
      and `just check` in a folder with a space in its path (Review Focus 3)
- [ ] Make them pass, commit

### Task 3: Docker Compose, scripts and non-code

**Files:** `template/` files conditional on `compose`, `scripts` and `noncode`

- [ ] The same test for the remaining six combinations; Compose also runs `just test`
- [ ] Make them pass, commit

### Task 4: Updates

**Files:** `tests/test_update.py`

- [x] `test_update_keeps_own_work_and_merges_template_changes` (Review Focus 4)
- [x] `test_update_does_not_restore_deleted_document` (Review Focus 5)
- [x] `test_light_to_full`: `copier update` with `checks=full` adds the full files without conflicts
- [x] Make them pass, commit

### Task 5: The template repository itself

**Files:** `LICENSE`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `AGENTS.md`, `CLAUDE.md`, `justfile`,
`docs/architecture.md`, `docs/decisions/`, `.github/workflows/ci.yml`, `.pre-commit-config.yaml`

- [x] Replace GPL-3.0 with MIT plus the note about generated files
- [ ] Run the full test suite, the repository's own checks, and a search for personal details
- [ ] Update `docs/assumptions.md` with what the build proved or changed, commit
