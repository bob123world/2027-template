"""Every combination of type and checks gives the expected, valid files."""

import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml
from conftest import ROOT, TYPES, files_in, generate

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
FULL_BY_TYPE = {"compose": {"tools/grype.yaml", "tools/scan_images.py"}}


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def parse_config_files(project: Path) -> None:
    for name in files_in(project):
        path = project / name
        if path.suffix == ".json":
            json.loads(read(path))
        elif path.suffix in {".yml", ".yaml"}:
            list(yaml.safe_load_all(read(path)))
        elif path.suffix == ".toml":
            tomllib.loads(read(path))


def test_paths_stay_short():
    """Windows allows 260 characters, and Copier works in a deep temporary folder."""
    longest = max((path.relative_to(ROOT).as_posix() for path in (ROOT / "template").rglob("*")), key=len)
    assert len(longest) <= 110, longest


def test_expected_files(project):
    expected = BASE | BY_TYPE[project.project_type]
    if project.checks == "full":
        expected = expected | FULL | FULL_BY_TYPE.get(project.project_type, set())
    assert files_in(project.path) == expected


def test_contents_are_clean(project):
    parse_config_files(project.path)
    for name in files_in(project.path):
        text = read(project.path / name)
        assert "\r" not in text, f"{name} has Windows line endings"
        assert text.endswith("\n") and not text.endswith("\n\n"), f"{name} must end with one newline"
        assert "\n\n\n" not in text or name.endswith((".py", "LICENSE")), f"{name} has stray blank lines"
        assert not re.search(r"{%|{#|(?<!\$){{ ", text), f"{name} has template syntax left"
    for skill in SKILLS:
        copies = [
            read(project.path / folder / "skills" / skill / "SKILL.md") for folder in (".agents", ".claude")
        ]
        assert copies[0] == copies[1]
        assert copies[0].startswith(f"---\nname: {skill}\ndescription: ")


def test_no_hooks_that_antivirus_programs_block(project):
    """Hooks that build new programs on the computer can hang there. See docs/decisions/0005."""
    hooks = yaml.safe_load(read(project.path / ".pre-commit-config.yaml"))["repos"]
    assert not [repo for repo in hooks if repo["repo"].endswith("/pre-commit-hooks")]
    for repo in hooks:
        for hook in repo["hooks"]:
            assert hook.get("language") != "python", hook["id"]
            if hook["id"] == "gitleaks":
                assert hook["stages"] == ["manual"]
    workflow = read(project.path / ".github/workflows/ci.yml")
    assert "just secrets" in workflow or "--hook-stage manual gitleaks" in workflow


def test_recipes_avoid_programs_made_by_uv(project):
    """Antivirus programs can hold pytest.exe and the like, which uv makes per project. Ruff is signed."""
    if project.project_type == "noncode":
        return
    for started in re.findall(r"uv run (\S+)", read(project.path / "justfile")):
        assert started in {"-m", "ruff", "--no-project"}, started


def test_scan_exceptions_are_narrow(project):
    """An exception hides one vulnerability in one package, and says why."""
    if (project.project_type, project.checks) != ("compose", "full"):
        return
    config = yaml.safe_load(read(project.path / "tools/grype.yaml"))
    assert set(config) == {"ignore"}
    for rule in config["ignore"]:
        assert set(rule) == {"vulnerability", "package", "reason"}
        assert rule["vulnerability"] and rule["package"]["name"] and rule["reason"]
    assert "grype.yaml" in read(project.path / "tools/scan_images.py")


def test_recipe_lines_are_indented(project):
    """Jinja can strip the spaces that a justfile needs."""
    if project.project_type == "noncode":
        return
    for line in read(project.path / "justfile").splitlines():
        assert re.match(r"$|#|\[| {4}\S|set |[\w-]+.*:", line), line


def test_agents_share_one_set_of_rules(project):
    assert read(project.path / "CLAUDE.md") == "@AGENTS.md\n"
    assert json.loads(read(project.path / ".gemini/settings.json"))["context"]["fileName"] == ["AGENTS.md"]
    rules = read(project.path / "AGENTS.md")
    assert len(rules.splitlines()) <= 150
    uses_just = project.project_type != "noncode"
    assert ("just check" in rules) == uses_just
    assert (
        "just check" in read(project.path / ".codex/rules/project.rules").replace('", "', " ")
    ) == uses_just
    allowed = json.loads(read(project.path / ".claude/settings.json"))["permissions"]["allow"]
    assert ("Bash(just check)" in allowed) == uses_just


def test_full_pins_actions_and_hooks(project):
    actions = re.findall(r"uses: \S+@(\S+)", read(project.path / ".github/workflows/ci.yml"))
    hooks = re.findall(r"rev: (\S+)", read(project.path / ".pre-commit-config.yaml"))
    assert actions and hooks
    pinned = [bool(re.fullmatch(r"[0-9a-f]{40}", version)) for version in actions + hooks]
    assert all(pinned) if project.checks == "full" else not any(pinned)


@pytest.mark.parametrize("project_type", TYPES)
def test_awkward_project_name(shared_template, tmp_path, project_type):
    name = 'Bob\'s "Café" & Co: 100%'
    answers = {"project_name": name, "project_slug": "bobs-cafe", "description": 'Says "hi" \\ & more: #1'}
    project = generate(shared_template, tmp_path / "out", project_type=project_type, checks="full", **answers)
    parse_config_files(project)
    assert read(project / "README.md").startswith(f"# {name}\n")
    if project_type == "python":
        assert (
            tomllib.loads(read(project / "pyproject.toml"))["project"]["description"]
            == answers["description"]
        )
    if project_type == "typescript":
        assert json.loads(read(project / "package.json"))["description"] == answers["description"]


def test_name_starting_with_digit(shared_template, tmp_path):
    project = generate(shared_template, tmp_path / "out", project_name="2027 Budget")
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
def test_licence_choices(shared_template, tmp_path, licence, text):
    project = generate(shared_template, tmp_path / "out", license=licence)
    assert text in read(project / "LICENSE")
