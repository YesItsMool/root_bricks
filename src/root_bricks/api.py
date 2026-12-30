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

from .core.apply import ApplyResult, apply_plan
from .core.model import Brick, Preset, ProjectSpec
from .core.plan import Plan, build_plan
from .errors import ValidationError
from .registry.loader import load_brick
from .registry.registry import Registry

if TYPE_CHECKING:
    from .cli.doctor import DoctorReport

__all__ = [
    "ApplyResult",
    "Brick",
    "Plan",
    "Preset",
    "ProjectSpec",
    "Registry",
    "create_project",
    "doctor",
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
    run_hooks: bool = True,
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
