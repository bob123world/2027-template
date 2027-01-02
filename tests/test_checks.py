"""Every generated project passes its own checks. Slow: this installs the tools of each project.

A project that passed is remembered in .project-checks/ and skipped until its files change, so an interrupted
run continues where it stopped. Delete that folder to check everything again.
"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import LEVELS, ROOT, TYPES, commit_all, files_in, generate

pytestmark = pytest.mark.project

TIME_LIMIT = 300
CHECK_ALL_FILES = ["uvx", "pre-commit", "run", "--all-files"]


def fingerprint(project: Path) -> str:
    """Identify what is checked: the generated files and this test. The answers file holds a changing path."""
    digest = hashlib.sha256(Path(__file__).read_bytes())
    for name in sorted(files_in(project) - {".copier-answers.yml"}):
        digest.update(name.encode() + b"\0" + (project / name).read_bytes() + b"\0")
    return digest.hexdigest()


def run(project: Path, *command: str) -> None:
    """Run a command, and fail with its output. A file takes the output, so a stuck child cannot block us."""
    program = shutil.which(command[0])
    assert program, f"{command[0]} is not installed"
    environment = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    log = project.parent / "output.txt"
    with log.open("wb") as output:
        process = subprocess.Popen(
            [program, *command[1:]], cwd=project, env=environment, stdout=output, stderr=subprocess.STDOUT
        )
        try:
            code = process.wait(timeout=TIME_LIMIT)
        except subprocess.TimeoutExpired:
            process.kill()
            code = f"none, stopped after {TIME_LIMIT} seconds"
    text = log.read_text(encoding="utf-8", errors="replace")
    assert code == 0, f"{' '.join(command)} gave exit code {code}\n{text}"


def docker_is_running() -> bool:
    try:
        return subprocess.run(["docker", "info"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def check_with_just(project: Path, project_type: str) -> None:
    run(project, "just", "setup")
    commit_all(project, "Add lock files")
    run(project, "just", "check")
    if project_type == "compose":
        run(project, "just", "test")
    run(project, "just", "fix")
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=project, capture_output=True, text=True)
    assert changed.stdout == "", "The starter files are not formatted"


@pytest.mark.parametrize("checks", LEVELS)
@pytest.mark.parametrize("project_type", TYPES)
def test_project_checks_pass(shared_template, tmp_path, project_type, checks):
    if project_type == "compose" and not docker_is_running():
        pytest.skip("Docker is not running")
    answers = {"project_name": f"Check {project_type} {checks}", "description": "Made by a test."}
    project = generate(
        shared_template, tmp_path / "my project", project_type=project_type, checks=checks, **answers
    )
    # SKIP leaves out pre-commit hooks, so such a run must not count as a complete one.
    left_out = os.environ.get("SKIP", "").replace(",", "+")
    label = "-".join(filter(None, [project_type, checks, sys.platform, left_out and f"without-{left_out}"]))
    passed, version = ROOT / ".project-checks" / label, fingerprint(project)
    if passed.is_file() and passed.read_text("utf-8") == version:
        pytest.skip("Passed before, and nothing changed since")
    if project_type == "noncode":
        run(project, "uvx", "pre-commit", "install")
        run(project, *CHECK_ALL_FILES)
    else:
        check_with_just(project, project_type)
    if sys.platform != "win32":  # antivirus programs can block the scanner, so it only runs on Linux
        run(project, *CHECK_ALL_FILES, "--hook-stage", "manual", "gitleaks")
    passed.parent.mkdir(exist_ok=True)
    passed.write_text(version, encoding="utf-8")
