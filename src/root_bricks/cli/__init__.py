"""CLI package for root_bricks.

Entry point for the ``root-bricks`` console script:

- v3 (default): ``create``/``init``/``new``, ``list``, ``info``, ``plan``,
  ``diff``, ``validate``, ``doctor``, ``config``, ``version``, ``--version``
  (see :mod:`root_bricks.cli.app`; the two-positional
  ``create <template> <name>`` form still scaffolds legacy templates)
- legacy full-stack generator: ``run --project_name ...`` (``run`` may be
  omitted when legacy flags are given) and the ``interactive`` wizard
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Sequence
from typing import Any


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch to the v3 CLI, the legacy generator, or the wizard."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "interactive":
        from .interactive import interactive_setup

        setup: Callable[[], Any] = interactive_setup
        setup()
        return 0
    if args and args[0] == "run":
        sys.argv = [sys.argv[0]] + args[1:]
        from .commands import main as _legacy_main

        legacy_main: Callable[[], Any] = _legacy_main
        legacy_main()
        return 0
    if args and args[0].startswith("--project_name"):
        sys.argv = [sys.argv[0]] + args
        from .commands import main as _legacy_main

        legacy_entry: Callable[[], Any] = _legacy_main
        legacy_entry()
        return 0
    from .app import main as _app_main

    return int(_app_main(args))


__all__ = ["main"]
