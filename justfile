# Commands for working on the template. Generated projects have their own justfile.
set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

# Show all commands
default:
    @just --list

# Install what is needed, once per computer
setup:
    uv sync
    uvx pre-commit install

# Format, and repair what can be repaired automatically
fix:
    uv run ruff check --fix .
    uv run ruff format .

# Generate all combinations and test updates
test:
    uv run pytest -n 4 -m "not project"

# Run the own checks of every generated project, one at a time to keep the computer usable. Takes several minutes.
test-projects:
    uv run pytest -m project

# Everything that must pass before a change is done
check: lint test

# Generate one project in tmp/, for example: just try typescript full
try type="python" checks="light":
    uv run copier copy --vcs-ref HEAD --defaults --overwrite --data project_name=Try --data user_name=Me --data project_type={{type}} --data checks={{checks}} . tmp/{{type}}-{{checks}}

[private]
lint:
    uvx pre-commit run --all-files
