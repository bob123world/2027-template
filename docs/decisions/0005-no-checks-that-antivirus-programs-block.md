# 0005. No checks that antivirus programs block

**Status:** accepted

## Situation

pre-commit builds some hooks as new programs on the computer. Antivirus programs do not know these files. On a
Windows computer with Norton, `trailing-whitespace-fixer.exe`, `check-added-large-files.exe` and `gitleaks.exe`
were held before they started. The checks then waited forever and the computer became unresponsive.

## Decision

- The hooks from `pre-commit-hooks` are left out.
- The secret scan with Gitleaks runs on GitHub, and locally only when asked for with `just secrets`.
- Small local checks run through `uv run`, not as a program that pre-commit builds.

## Alternatives

- Ask people to make an exception in their antivirus. That weakens their protection, and has to be repeated for
  every new version of a hook.
- Keep the hooks and skip them on Windows. Then the same check gives different results on different computers.

## Consequences

- No check stops large files or leftover merge markers. Formatters and linters still find most broken files.
- The secret scan runs after a push, which is too late for a public repository. Agents are told to look for
  secrets before each commit. GitHub also
  [stops many known secrets](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
  in pushes to public repositories, but not in private ones by default.
