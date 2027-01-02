"""Dependency resolution tests."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from root_bricks.core.graph import resolve
from root_bricks.errors import BrickNotFoundError, ConflictError
from root_bricks.registry import Registry


def test_dependencies_first_and_pulled_in(
    standard_registry: Registry,
) -> None:
    resolution = resolve(["fastapi", "postgres"], standard_registry)
    assert resolution.names == ("base", "fastapi", "postgres")
    assert any("pulled in dependency 'base'" in note for note in resolution.notes)


def test_requested_order_preserved(make_brick: Callable, make_registry: Callable) -> None:
    make_brick("a")
    make_brick("b")
    make_brick("c", requires=("a", "b"))
    resolution = resolve(["c"], make_registry())
    assert resolution.names == ("a", "b", "c")


def test_diamond_dependency_deduped(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick("base")
    make_brick("left", requires=("base",))
    make_brick("right", requires=("base",))
    make_brick("top", requires=("left", "right"))
    resolution = resolve(["top"], make_registry())
    assert resolution.names == ("base", "left", "right", "top")


def test_unknown_brick(standard_registry: Registry) -> None:
    with pytest.raises(BrickNotFoundError, match="nope"):
        resolve(["nope"], standard_registry)


def test_unknown_dependency_names_requirer(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick("needy", requires=("ghost",))
    with pytest.raises(BrickNotFoundError, match="needy.*ghost"):
        resolve(["needy"], make_registry())


def test_cycle_detected_with_path(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick("a", requires=("b",))
    make_brick("b", requires=("c",))
    make_brick("c", requires=("a",))
    with pytest.raises(ConflictError, match=r"cycle.*a -> b -> c -> a"):
        resolve(["a"], make_registry())


def test_explicit_conflict(make_brick: Callable, make_registry: Callable) -> None:
    make_brick("a", conflicts=("b",))
    make_brick("b")
    with pytest.raises(ConflictError, match="conflicts"):
        resolve(["a", "b"], make_registry())


def test_conflict_via_dependency(make_brick: Callable, make_registry: Callable) -> None:
    make_brick("a", conflicts=("b",))
    make_brick("b")
    make_brick("c", requires=("b",))
    with pytest.raises(ConflictError):
        resolve(["a", "c"], make_registry())


def test_exclusive_capability_collision(standard_registry: Registry) -> None:
    with pytest.raises(ConflictError, match="backend.*exclusive"):
        resolve(["fastapi", "express"], standard_registry)


def test_exclusive_collision_names_both(standard_registry: Registry) -> None:
    with pytest.raises(ConflictError) as excinfo:
        resolve(["express", "fastapi"], standard_registry)
    assert "express" in str(excinfo.value)
    assert "fastapi" in str(excinfo.value)


def test_non_exclusive_capability_can_repeat(
    standard_registry: Registry,
) -> None:
    # postgres and mongodb both provide "database", which is not exclusive.
    resolution = resolve(["postgres", "mongodb"], standard_registry)
    assert "postgres" in resolution
    assert "mongodb" in resolution
