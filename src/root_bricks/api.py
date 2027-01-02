"""Public Python API for root_bricks v3.

Typical use::

    from root_bricks import api
    from root_bricks.core.model import ProjectSpec

    spec = ProjectSpec(name="my-app", preset="mern")
    plan = api.plan_project(spec)          # inspect before writing
    result = api.create_project(spec)      # plan + transactional apply
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from .core.add import AddResult
from .core.add import add_bricks as _add_bricks
from .core.apply import ApplyResult, apply_plan
from .core.explain import ExplainReport
from .core.explain import build_registry_graph as _build_registry_graph
from .core.explain import explain_selection as _explain_selection
from .core.model import Brick, Preset, ProjectSpec
from .core.plan import Plan, build_plan
from .errors import ValidationError
from .registry.loader import load_brick
from .registry.registry import Registry

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from .cli.doctor import DoctorReport

__all__ = [
    "AddResult",
    "ApplyResult",
    "Brick",
    "ExplainReport",
    "Plan",
    "Preset",
    "ProjectSpec",
    "Registry",
    "add_bricks",
    "create_project",
    "dependency_graph",
    "doctor",
    "explain_project",
    "list_bricks",
    "list_presets",
    "plan_project",
    "validate_brick",
]


def _registry(registry: Registry | None) -> Registry:
    return registry if registry is not None else Registry()


def list_bricks(registry: Registry | None = None) -> tuple[Brick, ...]:
    """All bricks visible to ``registry`` (a fresh default one if omitted)."""
    return _registry(registry).all()


def list_presets(registry: Registry | None = None) -> tuple[Preset, ...]:
    return _registry(registry).presets()


def plan_project(spec: ProjectSpec, registry: Registry | None = None) -> Plan:
    """Build a plan without writing anything to disk."""
    return build_plan(spec, _registry(registry))


def create_project(
    spec: ProjectSpec,
    *,
    force: bool = False,
    run_hooks: bool = False,
    registry: Registry | None = None,
) -> ApplyResult:
    """Plan and transactionally apply a project generation."""
    plan = plan_project(spec, registry)
    return apply_plan(plan, force=force, run_hooks=run_hooks)


def validate_brick(path: Path) -> Brick:
    """Load a brick directory and check it is structurally complete.

    Stricter than the registry loader: a ``files/`` directory must exist,
    since a brick that generates nothing is almost certainly a mistake
    when validated explicitly.
    """
    brick = load_brick(Path(path), source="local")
    if not brick.files_dir.is_dir():
        raise ValidationError(
            f"brick {brick.name!r} at {path} has no files/ directory"
        )
    return brick


def add_bricks(
    target: Path,
    bricks: Sequence[str],
    *,
    variables: Mapping[str, object] | None = None,
    answers: Mapping[str, object] | None = None,
    dry_run: bool = False,
    force: bool = False,
    run_hooks: bool = False,
    prune: bool = False,
    registry: Registry | None = None,
) -> AddResult:
    """Add one or more bricks into an existing ``.root-bricks/`` project."""
    return _add_bricks(
        target,
        bricks,
        variables=variables,
        answers=answers,
        dry_run=dry_run,
        force=force,
        run_hooks=run_hooks,
        prune=prune,
        registry=_registry(registry),
    )


def explain_project(
    spec: ProjectSpec, registry: Registry | None = None
) -> ExplainReport:
    """Explain resolved bricks, wiring, variables, and conditionals for ``spec``."""
    return _explain_selection(spec, _registry(registry))


def dependency_graph(registry: Registry | None = None) -> ExplainReport:
    """Return the full brick dependency/conflict/exclusive graph."""
    return _build_registry_graph(_registry(registry))


def doctor(target: Path | None = None) -> DoctorReport:
    """Run environment/project health checks (see ``cli.doctor``)."""
    # Lazy import: cli.doctor is a CLI-layer module and importing it at
    # module load would couple the public API to CLI internals.
    try:
        from .cli.doctor import run_doctor
    except ImportError as exc:  # pragma: no cover - doctor ships with CLI
        raise ImportError(
            "root_bricks.cli.doctor is not available in this build"
        ) from exc
    return run_doctor(target)
