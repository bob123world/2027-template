"""Shared helpers: a tagged copy of the template, and a function that generates a project from it."""

import shutil
import subprocess
from pathlib import Path

import copier
import pytest

ROOT = Path(__file__).parent.parent
TYPES = ["python", "typescript", "compose", "scripts", "noncode"]
LEVELS = ["light", "full"]
TEMPLATE_PARTS = ["copier.yml", "template", "includes", ".gitattributes"]


def git(folder: Path, *args: str) -> str:
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    command = ["git", *identity, "-c", "core.safecrlf=false", *args]
    return subprocess.run(command, cwd=folder, check=True, capture_output=True, text=True).stdout


def commit_all(folder: Path, message: str) -> None:
    git(folder, "add", "--all")
    git(folder, "commit", "--no-verify", "--message", message)


def release(template: Path, version: str) -> None:
    """Commit the current state of the template copy and tag it."""
    commit_all(template, version)
    git(template, "tag", version)


@pytest.fixture
def template_repo(tmp_path: Path) -> Path:
    """Copy the working tree, so tests see uncommitted changes and can release new versions."""
    repo = tmp_path / "template-repo"
    repo.mkdir()
    for part in TEMPLATE_PARTS:
        source = ROOT / part
        if source.is_dir():
            shutil.copytree(source, repo / part)
        else:
            shutil.copy(source, repo / part)
    git(repo, "init", "--initial-branch=main")
    release(repo, "2027.1.0")
    return repo


def generate(template: Path, dest: Path, **answers: str) -> Path:
    """Generate a project without asking questions and put it under version control."""
    data = {"project_name": "My Project", "user_name": "Test Author", **answers}
    copier.run_copy(str(template), dest, data=data, defaults=True, quiet=True)
    git(dest, "init", "--initial-branch=main")
    commit_all(dest, "Start project")
    return dest


def files_in(folder: Path) -> set[str]:
    return set(git(folder, "ls-files").splitlines())
