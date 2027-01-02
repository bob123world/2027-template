"""Shared helpers: a tagged copy of the template, and a function that generates a project from it."""

import shutil
import subprocess
from dataclasses import dataclass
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
    """Commit everything, also when nothing changed: not every project type gets a lock file."""
    git(folder, "add", "--all")
    git(folder, "commit", "--no-verify", "--allow-empty", "--message", message)


def release(template: Path, version: str) -> None:
    """Commit the current state of the template copy and tag it."""
    commit_all(template, version)
    git(template, "tag", version)


def copy_template(repo: Path) -> Path:
    """Copy the working tree, so tests see uncommitted changes and can release new versions."""
    repo.mkdir()
    for part in TEMPLATE_PARTS:
        source = ROOT / part
        if source.is_dir():
            shutil.copytree(source, repo / part)
        else:
            shutil.copy(source, repo / part)
    return repo


@pytest.fixture
def template_repo(tmp_path: Path) -> Path:
    """A released copy under version control, which a test may change. Needed for updates."""
    repo = copy_template(tmp_path / "template-repo")
    git(repo, "init", "--initial-branch=main")
    release(repo, "2027.1.0")
    return repo


@pytest.fixture(scope="session")
def shared_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A plain folder for tests that only read it. Without Git, Copier is much faster."""
    return copy_template(tmp_path_factory.mktemp("shared") / "template-repo")


@dataclass(frozen=True)
class Project:
    path: Path
    project_type: str
    checks: str


@pytest.fixture(
    scope="session",
    params=[
        pytest.param(
            (project_type, level),
            id=f"{project_type}-{level}",
            marks=pytest.mark.xdist_group(f"{project_type}-{level}"),
        )
        for project_type in TYPES
        for level in LEVELS
    ],
)
def project(request, shared_template: Path, tmp_path_factory: pytest.TempPathFactory) -> Project:
    """A generated project for each combination. The folder name has a space on purpose."""
    project_type, level = request.param
    dest = tmp_path_factory.mktemp("out") / "my project"
    return Project(
        generate(shared_template, dest, project_type=project_type, checks=level), project_type, level
    )


def generate(template: Path, dest: Path, **answers: str) -> Path:
    """Generate a project without asking questions and put it under version control."""
    data = {"project_name": "My Project", "user_name": "Test Author", **answers}
    copier.run_copy(str(template), dest, data=data, defaults=True, quiet=True)
    git(dest, "init", "--initial-branch=main")
    commit_all(dest, "Start project")
    return dest


def files_in(folder: Path) -> set[str]:
    return set(git(folder, "ls-files").splitlines())
