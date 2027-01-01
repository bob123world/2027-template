# 0002. just instead of make

**Status:** accepted

## Situation

Every project needs the same short commands, for people, agents and CI, on Windows and Linux.

## Decision

Use [just](https://just.systems/). It is one program, and uv can install it on every system.

## Alternatives

- make: not available on Windows by default, and its rules for tabs and files get in the way.
- Scripts in `package.json` or `pyproject.toml`: different for each language.

## Consequences

People install one extra tool. Lines in a `justfile` must work in PowerShell and in `sh`, so longer logic goes in
a script.
