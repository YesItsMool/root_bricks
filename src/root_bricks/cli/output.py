"""Human / JSON output helpers for the root_bricks CLI.

Every command produces two renderings of the same result: a ``data`` dict
for machines and a ``human`` string for terminals.  :func:`emit` picks one.
In JSON mode exactly one JSON object is written to stdout, so callers can
pipe the output straight into ``jq`` or ``json.loads``.  Errors follow the
same rule via :func:`emit_error`: a JSON object on stdout in JSON mode, a
plain ``error: ...`` line on stderr otherwise.
"""

from __future__ import annotations

import json
import sys
from typing import Any


def emit(data: dict[str, Any], human: str, json_mode: bool) -> None:
    """Write ``data`` as JSON or ``human`` as text, per ``json_mode``."""
    if json_mode:
        sys.stdout.write(json.dumps(data, indent=2, default=str) + "\n")
        return
    if human:
        sys.stdout.write(human if human.endswith("\n") else human + "\n")


def emit_error(message: str, exit_code: int, json_mode: bool) -> int:
    """Report an error and return ``exit_code`` for convenient returning."""
    if json_mode:
        payload = {"error": message, "exit_code": exit_code}
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    else:
        sys.stderr.write(f"error: {message}\n")
    return exit_code
