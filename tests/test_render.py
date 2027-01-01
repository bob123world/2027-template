"""Every combination of type and checks gives the expected, valid files."""

import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml
from conftest import LEVELS, TYPES, files_in, generate

SKILLS = ["decision-record", "finish-change", "update-architecture"]

BASE = {
    ".agents/sync_skills.py",
    *(f"{folder}/skills/{skill}/SKILL.md" for folder in (".agents", ".claude") for skill in SKILLS),
    ".claude/settings.json",
    ".codex/rules/project.rules",
    ".copier-answers.yml",
    ".editorconfig",
    ".gemini/settings.json",
    ".gitattributes",
    ".github/workflows/ci.yml",
    ".gitignore",
    ".markdownlint-cli2.yaml",
    ".pre-commit-config.yaml",
    "AGENTS.md",
    "CLAUDE.md",
    "LICENSE",
    "README.md",
    "docs/architecture.md",
    "docs/assumptions.md",
    "docs/decisions/0001-start-from-template.md",
    "docs/decisions/README.md",
    "docs/plan.md",
}
FULL = {".github/dependabot.yml", "CHANGELOG.md"}
BY_TYPE = {
    "python": {
        ".python-version",
        "justfile",
        "pyproject.toml",
        "src/my_project/__init__.py",
        "src/my_project/__main__.py",
        "src/my_project/cli.py",
        "tests/test_cli.py",
    },
    "typescript": {
        ".node-version",
        "biome.json",
        "justfile",
        "package.json",
        "src/cli.ts",
        "src/greet.ts",
        "tests/greet.test.ts",
        "tsconfig.json",
    },
    "compose": {
        ".env.example",
        "compose.yaml",
        "config/Caddyfile",
        "docs/operations.md",
        "justfile",
    },
    "scripts": {
        "PSScriptAnalyzerSettings.psd1",
        "justfile",
        "scripts/Backup-Folder.ps1",
        "scripts/backup-folder.sh",
        "tests/Backup-Folder.Tests.ps1",
        "tests/backup-folder.bats",
        "tools/Invoke-Check.ps1",
    },
    "noncode": {"data/README.md", "data/private/.gitignore", "notes/README.md"},
}
FULL_BY_TYPE = {"compose": {"tools/scan_images.py"}}

combinations = pytest.mark.parametrize(
    ("project_type", "checks"), [(project_type, level) for project_type in TYPES for level in LEVELS]
)


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def parse_config_files(project: Path) -> None:
    for name in files_in(project):
        path = project / name
        if path.suffix == ".json":
            json.loads(read(path))
        elif path.suffix in {".yml", ".yaml"}:
            yaml.safe_load(read(path))
        elif path.suffix == ".toml":
            tomllib.loads(read(path))


@combinations
def test_expected_files(template_repo, tmp_path, project_type, checks):
    project = generate(template_repo, tmp_path / "out", project_type=project_type, checks=checks)
    expected = BASE | BY_TYPE[project_type]
    if checks == "full":
        expected = expected | FULL | FULL_BY_TYPE.get(project_type, set())
    assert files_in(project) == expected


@combinations
def test_contents_are_clean(template_repo, tmp_path, project_type, checks):
    project = generate(template_repo, tmp_path / "out", project_type=project_type, checks=checks)
    parse_config_files(project)
    for name in files_in(project):
        text = read(project / name)
        assert "\r" not in text, f"{name} has Windows line endings"
        assert text.endswith("\n") and not text.endswith("\n\n"), f"{name} must end with one newline"
        assert "\n\n\n" not in text or name.endswith((".py", "LICENSE")), f"{name} has stray blank lines"
        assert not re.search(r"{%|{#|(?<!\$){{ ", text), f"{name} has template syntax left"
    for skill in SKILLS:
        copies = [read(project / folder / "skills" / skill / "SKILL.md") for folder in (".agents", ".claude")]
        assert copies[0] == copies[1]
        assert copies[0].startswith(f"---\nname: {skill}\ndescription: ")


@combinations
def test_agents_share_one_set_of_rules(template_repo, tmp_path, project_type, checks):
    project = generate(template_repo, tmp_path / "out", project_type=project_type, checks=checks)
    assert read(project / "CLAUDE.md") == "@AGENTS.md\n"
    assert json.loads(read(project / ".gemini/settings.json"))["context"]["fileName"] == ["AGENTS.md"]
    rules = read(project / "AGENTS.md")
    assert len(rules.splitlines()) <= 150
    uses_just = project_type != "noncode"
    assert ("just check" in rules) == uses_just
    assert ("just check" in read(project / ".codex/rules/project.rules").replace('", "', " ")) == uses_just
    allowed = json.loads(read(project / ".claude/settings.json"))["permissions"]["allow"]
    assert ("Bash(just check)" in allowed) == uses_just


@combinations
def test_full_pins_workflow_actions(template_repo, tmp_path, project_type, checks):
    project = generate(template_repo, tmp_path / "out", project_type=project_type, checks=checks)
    actions = re.findall(r"uses: (\S+)", read(project / ".github/workflows/ci.yml"))
    assert actions
    pinned = [bool(re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", action)) for action in actions]
    assert all(pinned) if checks == "full" else not any(pinned)


@pytest.mark.parametrize("project_type", TYPES)
def test_awkward_project_name(template_repo, tmp_path, project_type):
    name = "Bob's \"Café\" & Co: 100%"
    answers = {"project_name": name, "project_slug": "bobs-cafe", "description": 'Says "hi" \\ & more: #1'}
    project = generate(template_repo, tmp_path / "out", project_type=project_type, checks="full", **answers)
    parse_config_files(project)
    assert read(project / "README.md").startswith(f"# {name}\n")
    if project_type == "python":
        assert tomllib.loads(read(project / "pyproject.toml"))["project"]["description"] == answers["description"]
    if project_type == "typescript":
        assert json.loads(read(project / "package.json"))["description"] == answers["description"]


def test_name_starting_with_digit(template_repo, tmp_path):
    project = generate(template_repo, tmp_path / "out", project_name="2027 Budget")
    assert tomllib.loads(read(project / "pyproject.toml"))["project"]["name"] == "2027-budget"
    assert (project / "src/app_2027_budget/cli.py").is_file()


@pytest.mark.parametrize(
    ("licence", "text"),
    [
        ("mit", "MIT License"),
        ("apache-2.0", "Apache License"),
        ("gpl-3.0", "GNU GENERAL PUBLIC LICENSE"),
        ("private", "All rights reserved"),
    ],
)
def test_licence_choices(template_repo, tmp_path, licence, text):
    project = generate(template_repo, tmp_path / "out", license=licence)
    assert text in read(project / "LICENSE")
