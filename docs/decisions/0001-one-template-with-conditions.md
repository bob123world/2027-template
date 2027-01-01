# 0001. One template folder with conditions

**Status:** accepted

## Situation

Five project types share the same base. That base should change in one place.

## Decision

All files are in one `template/` folder. A condition in the file name decides which projects get a file. This was
chosen by the owner.

## Alternatives

- A complete folder per type. Easier to read, but every shared change is needed five times.
- A base repository with add-on repositories. Cleaner, but each project then needs several commands to start
  and to update.

## Consequences

Shared files such as `AGENTS.md` contain conditions and are harder to read. Tests therefore generate all ten
combinations. File names must stay short: the first version had names that passed the Windows path limit.
