"""Copy the skills from .agents/skills to .claude/skills, or check that both are the same.

Codex, Gemini CLI and Antigravity read .agents/skills. Claude Code reads .claude/skills.
Edit skills in .agents/skills only.
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / ".agents" / "skills"
COPY = ROOT / ".claude" / "skills"


def contents(folder: Path) -> dict[str, bytes]:
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def main() -> int:
    source, copy = contents(SOURCE), contents(COPY)
    different = sorted(name for name in source.keys() | copy.keys() if source.get(name) != copy.get(name))
    if not different:
        return 0
    if "--check" in sys.argv:
        print("These skill files differ between .agents/skills and .claude/skills:")
        print("\n".join(f"  {name}" for name in different))
        print("Edit .agents/skills, then run: uv run --no-project .agents/sync_skills.py")
        return 1
    only_in_copy = sorted(copy.keys() - source.keys())
    if only_in_copy:
        print("These files exist only in .claude/skills. Move them to .agents/skills or delete them first:")
        print("\n".join(f"  {name}" for name in only_in_copy))
        return 1
    shutil.copytree(SOURCE, COPY, dirs_exist_ok=True)
    print("Updated .claude/skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
