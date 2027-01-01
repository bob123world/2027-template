"""Every generated project passes its own checks. Slow: this installs the tools of each project."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest
from conftest import LEVELS, TYPES, commit_all, generate

pytestmark = pytest.mark.project

CHECK_ALL_FILES = ["uvx", "pre-commit", "run", "--all-files"]


def run(project: Path, *command: str) -> None:
    program = shutil.which(command[0])
    assert program, f"{command[0]} is not installed"
    environment = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    result = subprocess.run(
        [program, *command[1:]],
        cwd=project,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, f"{' '.join(command)}\n{result.stdout}\n{result.stderr}"


def docker_is_running() -> bool:
    docker = shutil.which("docker")
    return bool(docker) and subprocess.run([docker, "info"], capture_output=True).returncode == 0


@pytest.mark.parametrize("checks", LEVELS)
@pytest.mark.parametrize("project_type", TYPES)
def test_project_checks_pass(shared_template, tmp_path, project_type, checks):
    if project_type == "compose" and not docker_is_running():
        pytest.skip("Docker is not running")
    answers = {"project_name": f"Check {project_type} {checks}", "description": "Made by a test."}
    project = generate(
        shared_template, tmp_path / "my project", project_type=project_type, checks=checks, **answers
    )
    if project_type == "noncode":
        run(project, "uvx", "pre-commit", "install")
        run(project, *CHECK_ALL_FILES)
        run(project, *CHECK_ALL_FILES, "--hook-stage", "manual", "gitleaks-history")
        return
    run(project, "just", "setup")
    commit_all(project, "Add lock files")
    run(project, "just", "check")
    if project_type == "compose":
        run(project, "just", "test")
    run(project, "just", "fix")
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=project, capture_output=True, text=True)
    assert changed.stdout == "", "The starter files are not formatted"
