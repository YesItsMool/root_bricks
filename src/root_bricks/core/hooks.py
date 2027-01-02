"""Lifecycle hooks declared by bricks in ``[hooks] post_apply``.

Hook commands are shell strings from ``brick.toml``, run with ``cwd`` set to
the generated project. Built-in bricks ship with no hooks, and hooks are
skipped by default unless the caller explicitly opts in (``--allow-hooks``
on the CLI or ``run_hooks=True`` in the Python API).
"""

from __future__ import annotations

import os
import subprocess
from typing import TYPE_CHECKING

from ..errors import ApplyError

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

    from .model import Brick

__all__ = ["DEFAULT_HOOK_TIMEOUT", "collect_hooks", "run_hooks"]

DEFAULT_HOOK_TIMEOUT = 300.0


def collect_hooks(
    bricks: Sequence[Brick], event: str = "post_apply"
) -> tuple[tuple[str, str], ...]:
    """``(brick_name, command)`` pairs for ``event``, in brick order."""
    pairs: list[tuple[str, str]] = []
    for brick in bricks:
        for command in brick.hooks.get(event, ()):
            pairs.append((brick.name, command))
    return tuple(pairs)


def run_hooks(
    bricks: Sequence[Brick],
    target: Path,
    event: str = "post_apply",
    *,
    runner: Callable[..., subprocess.CompletedProcess[str]] | None = None,
    timeout: float | None = DEFAULT_HOOK_TIMEOUT,
) -> tuple[str, ...]:
    """Run every ``event`` hook; return the commands that succeeded.

    Stops at the first failure and raises :class:`ApplyError` naming the
    brick, command, exit code, and the tail of its output.
    """
    run = runner if runner is not None else subprocess.run
    env = dict(os.environ)
    env["ROOT_BRICKS_PROJECT_DIR"] = str(target)
    completed: list[str] = []
    for brick_name, command in collect_hooks(bricks, event):
        try:
            proc = run(
                command,
                shell=True,
                cwd=str(target),
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired as exc:
            raise ApplyError(
                f"hook from brick {brick_name!r} timed out after {timeout}s: "
                f"{command}"
            ) from exc
        except OSError as exc:
            raise ApplyError(
                f"hook from brick {brick_name!r} could not start: {command}: {exc}"
            ) from exc
        if proc.returncode != 0:
            output = _output_tail(proc)
            raise ApplyError(
                f"hook from brick {brick_name!r} failed with exit code "
                f"{proc.returncode}: {command}"
                + (f"\n{output}" if output else "")
            )
        completed.append(command)
    return tuple(completed)


def _output_tail(proc: subprocess.CompletedProcess[str], limit: int = 2000) -> str:
    parts: list[str] = []
    for label, text in (("stdout", proc.stdout), ("stderr", proc.stderr)):
        if text and text.strip():
            parts.append(f"{label}:\n{text.strip()[-limit:]}")
    return "\n".join(parts)

