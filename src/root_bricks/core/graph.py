"""Dependency resolution over the brick graph.

``resolve`` pulls in ``requires`` transitively and returns bricks in
topological order (dependencies first). It detects dependency cycles,
explicit ``conflicts``, and exclusive-capability collisions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from ..errors import BrickNotFoundError, ConflictError

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .model import Brick

__all__ = ["BrickSource", "Resolution", "resolve"]


class BrickSource(Protocol):
    """Anything that can look a brick up by name (the Registry)."""

    def get(self, name: str) -> Brick: ...


@dataclass(frozen=True)
class Resolution:
    bricks: tuple[Brick, ...]  # topo order, dependencies first
    notes: tuple[str, ...] = ()

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(brick.name for brick in self.bricks)

    def __contains__(self, name: object) -> bool:
        return any(brick.name == name for brick in self.bricks)


def resolve(requested: Sequence[str], registry: BrickSource) -> Resolution:
    """Resolve ``requested`` brick names against ``registry``.

    Raises :class:`BrickNotFoundError` for unknown bricks and
    :class:`ConflictError` for cycles, conflicts, and exclusive
    capability collisions.
    """
    ordered: list[Brick] = []
    notes: list[str] = []
    state: dict[str, str] = {}  # name -> "visiting" | "done"
    stack: list[str] = []
    requested_set = set(requested)

    def visit(name: str, required_by: str | None) -> None:
        status = state.get(name)
        if status == "done":
            return
        if status == "visiting":
            start = stack.index(name)
            cycle = [*stack[start:], name]
            raise ConflictError(
                "brick dependency cycle detected: " + " -> ".join(cycle)
            )
        try:
            brick = registry.get(name)
        except BrickNotFoundError:
            if required_by is not None:
                raise BrickNotFoundError(
                    f"brick {required_by!r} requires {name!r}, "
                    "which is not in the registry"
                ) from None
            raise
        state[name] = "visiting"
        stack.append(name)
        for dependency in brick.requires:
            visit(dependency, name)
        stack.pop()
        state[name] = "done"
        ordered.append(brick)
        if name not in requested_set and required_by is not None:
            notes.append(f"pulled in dependency {name!r} required by {required_by!r}")

    for name in requested:
        visit(name, None)

    _check_conflicts(ordered)
    _check_exclusive(ordered)
    return Resolution(bricks=tuple(ordered), notes=tuple(notes))


def _check_conflicts(bricks: list[Brick]) -> None:
    selected = {brick.name for brick in bricks}
    problems: list[str] = []
    seen_pairs: set[tuple[str, str]] = set()
    for brick in bricks:
        for other in brick.conflicts:
            if other in selected:
                pair = (min(brick.name, other), max(brick.name, other))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    problems.append(
                        f"brick {pair[0]!r} conflicts with brick {pair[1]!r}"
                    )
    if problems:
        raise ConflictError("; ".join(problems))


def _check_exclusive(bricks: list[Brick]) -> None:
    exclusive_caps: set[str] = set()
    for brick in bricks:
        exclusive_caps.update(brick.exclusive)
    problems: list[str] = []
    for capability in sorted(exclusive_caps):
        providers = [b.name for b in bricks if capability in b.provides]
        if len(providers) > 1:
            problems.append(
                f"capability {capability!r} is exclusive but provided by "
                f"both {providers[0]!r} and {providers[1]!r}"
                + (f" (and {', '.join(providers[2:])})" if len(providers) > 2 else "")
            )
    if problems:
        raise ConflictError("; ".join(problems))
