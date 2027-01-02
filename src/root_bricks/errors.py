"""Exception hierarchy for root_bricks v3.

Every error raised by the v3 engine derives from :class:`RootBricksError`
and carries a process ``exit_code`` so the CLI can map failures to exit
statuses without string matching.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Sequence


class RootBricksError(Exception):
    """Base class for all root_bricks errors."""

    exit_code: int = 1


class UsageError(RootBricksError):
    """The caller supplied invalid arguments or an invalid combination."""

    exit_code = 2


class ValidationError(RootBricksError):
    """One or more values failed validation.

    ``errors`` holds the individual problems so callers can report every
    problem at once instead of failing on the first one.
    """

    exit_code = 3

    def __init__(
        self,
        message: str = "",
        *,
        errors: Sequence[str] | None = None,
    ) -> None:
        self.errors: list[str] = list(errors) if errors else []
        if not message and self.errors:
            message = "; ".join(self.errors)
        elif self.errors and message not in self.errors:
            # Keep the headline message visible alongside the details.
            self.errors = [message, *self.errors]
        super().__init__(message)


class ConflictError(RootBricksError):
    """Bricks conflict: dependency cycle, explicit conflict, exclusive
    capability collision, or two bricks writing different content to the
    same output path."""

    exit_code = 4


class BrickNotFoundError(RootBricksError):
    """A requested brick (or preset) is not in the registry."""

    exit_code = 1


class ApplyError(RootBricksError):
    """Applying a plan failed.

    ``result`` is set when files were written successfully but a later
    step (a post-apply hook) failed, so callers can still report exactly
    what landed on disk.
    """

    exit_code = 1

    def __init__(self, message: str = "", *, result: Any = None) -> None:
        super().__init__(message)
        self.result: Any = result


class RenderError(RootBricksError):
    """A brick template or filename could not be rendered."""

    exit_code = 1
