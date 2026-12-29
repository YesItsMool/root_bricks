"""CLI package for root_bricks.

Entry point for the ``root-bricks`` console script:
``root-bricks run --project_name ...`` (non-interactive) or
``root-bricks interactive`` (wizard). ``run`` may be omitted.
"""

import sys


def main():
    """Dispatch to the interactive wizard or the argparse CLI."""
    args = sys.argv[1:]
    if args and args[0] == "interactive":
        from .interactive import interactive_setup

        interactive_setup()
        return
    if args and args[0] == "run":
        sys.argv = [sys.argv[0]] + args[1:]
    from .commands import main as _main

    _main()
