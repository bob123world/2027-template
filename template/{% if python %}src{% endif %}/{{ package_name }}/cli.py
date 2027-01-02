"""Commands. Keep them thin, and put the logic in functions that are easy to test."""

from typing import Annotated

import typer

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """Run one of the commands below."""


def greeting(name: str) -> str:
    """Return a greeting for one person."""
    return f"Hello, {name}!"


@app.command()
def greet(name: Annotated[str, typer.Argument(help="Who to greet.")] = "world") -> None:
    """Say hello. This is an example, so replace it with your own command."""
    typer.echo(greeting(name))
