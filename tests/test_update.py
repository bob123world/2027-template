"""Existing projects can take over template changes without losing their own work."""

import copier
from conftest import commit_all, files_in, generate, git, release


def update(project, **answers):
    copier.run_update(project, data=answers, defaults=True, overwrite=True, quiet=True)


def assert_no_conflicts(project):
    for name in files_in(project):
        assert "<<<<<<<" not in (project / name).read_text("utf-8"), f"{name} has a merge conflict"
    assert not list(project.rglob("*.rej"))


def test_update_keeps_own_work_and_merges_template_changes(template_repo, tmp_path):
    project = generate(template_repo, tmp_path / "out")
    own_rule = "- Amounts are always in euro cents.\n"
    with (project / "AGENTS.md").open("a", encoding="utf-8", newline="\n") as rules:
        rules.write(own_rule)
    (project / "README.md").write_text("# Mine\n", encoding="utf-8")
    (project / "src/my_project/cli.py").write_text("# mine\n", encoding="utf-8")
    commit_all(project, "Own work")

    rules = template_repo / "template/AGENTS.md.jinja"
    text = rules.read_text("utf-8")
    assert "\n## Conventions\n" in text
    changed = text.replace("\n## Conventions\n", "\n## Conventions\n\n- A new shared rule.", 1)
    rules.write_text(changed, encoding="utf-8", newline="\n")
    readme = template_repo / "template/README.md.jinja"
    readme.write_text(readme.read_text("utf-8") + "\nNew template text.\n", encoding="utf-8", newline="\n")
    release(template_repo, "2027.1.1")

    update(project)

    merged = (project / "AGENTS.md").read_text("utf-8")
    assert own_rule in merged and "- A new shared rule." in merged
    assert (project / "README.md").read_text("utf-8") == "# Mine\n"
    assert (project / "src/my_project/cli.py").read_text("utf-8") == "# mine\n"
    assert "_commit: 2027.1.1" in (project / ".copier-answers.yml").read_text("utf-8")
    assert_no_conflicts(project)


def test_update_does_not_restore_deleted_document(template_repo, tmp_path):
    project = generate(template_repo, tmp_path / "out")
    git(project, "rm", "--quiet", "docs/plan.md")
    commit_all(project, "No plan needed")
    (template_repo / "template/.editorconfig").open("a", newline="\n").write("\n[*.new]\nindent_size = 2\n")
    release(template_repo, "2027.2.0")

    update(project)

    assert "[*.new]" in (project / ".editorconfig").read_text("utf-8")
    assert not (project / "docs/plan.md").exists()


def test_light_to_full(template_repo, tmp_path):
    project = generate(template_repo, tmp_path / "out", checks="light")
    assert "pyright" not in (project / "pyproject.toml").read_text("utf-8")

    update(project, checks="full")

    assert (project / ".github/dependabot.yml").is_file()
    assert (project / "CHANGELOG.md").is_file()
    assert "pyright" in (project / "pyproject.toml").read_text("utf-8")
    assert "checks: full" in (project / ".copier-answers.yml").read_text("utf-8")
    assert_no_conflicts(project)
