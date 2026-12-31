"""CLI package for root_bricks.

Entry point for the ``root-bricks`` console script:

- v2: ``list``, ``create``/``init``/``new``, ``doctor``, ``validate``,
  ``--version`` (see :mod:`root_bricks.cli.app`)
- legacy full-stack generator: ``run --project_name ...`` (``run`` may be
  omitted when legacy flags are given) and ``interactive`` wizard
"""

import sys


def main(argv=None):
    """Dispatch to the v2 CLI, the legacy generator, or the wizard."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "interactive":
        from .interactive import interactive_setup

        interactive_setup()
        return 0
    if args and args[0] == "run":
        sys.argv = [sys.argv[0]] + args[1:]
        from .commands import main as _legacy_main

        _legacy_main()
        return 0
    if args and args[0].startswith("--project_name"):
        sys.argv = [sys.argv[0]] + args
        from .commands import main as _legacy_main

        _legacy_main()
        return 0
    from .app import main as _app_main

    return _app_main(args)
