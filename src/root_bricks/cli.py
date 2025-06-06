"""Command line interface for ``root_bricks``."""

from __future__ import annotations

import sys

import typer

from .cli import commands, interactive


app = typer.Typer(help="Utilities for generating project scaffolding")


@app.command("run", context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def run(ctx: typer.Context) -> None:
    """Run non-interactive project generation.

    All additional arguments are forwarded to :mod:`root_bricks.cli.commands`.
    """

    sys.argv = [sys.argv[0]] + list(ctx.args)
    commands.main()


@app.command("interactive")
def interactive_cmd() -> None:
    """Start the interactive project generator."""

    interactive.interactive_setup()


def main() -> None:
    """Entry point for the ``root-bricks`` console script."""

    app()


if __name__ == "__main__":
    main()
