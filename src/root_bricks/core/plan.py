"""Plan construction: resolve bricks, build context, render every file,
and classify each output against the target directory.

A plan is pure data — building one never writes to disk — so ``plan`` and
``diff`` CLI commands and ``--dry-run`` are all just views of it.
"""

from __future__ import annotations

import difflib
import hashlib
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from ..errors import ConflictError, ValidationError
from ..render.renderer import Renderer
from .graph import Resolution, resolve
from .manifest import redacted_variables
from .variables import build_context

if TYPE_CHECKING:
    from ..registry.registry import Registry
    from .model import ProjectSpec

__all__ = ["FileAction", "Plan", "build_plan", "render_diff"]

ActionKind = Literal["create", "overwrite", "unchanged", "skip"]


@dataclass(frozen=True)
class FileAction:
    path: str  # posix relative path inside the target
    action: ActionKind
    content: bytes
    sha256: str
    source_brick: str
    mode: int = 0o644


@dataclass
class Plan:
    spec: ProjectSpec
    resolution: Resolution
    context: dict[str, Any]  # final variables, secrets included
    actions: tuple[FileAction, ...]
    notes: tuple[str, ...] = ()
    target: Path = field(default_factory=Path.cwd)
    secret_variables: frozenset[str] = frozenset()

    @property
    def bricks(self) -> tuple[str, ...]:
        return self.resolution.names

    def summary(self) -> dict[str, Any]:
        counts: dict[str, int] = {
            "create": 0,
            "overwrite": 0,
            "unchanged": 0,
            "skip": 0,
        }
        for action in self.actions:
            counts[action.action] += 1
        return {
            "project_name": self.context.get("project_name", self.spec.name),
            "target": str(self.target),
            "preset": self.context.get("preset"),
            "bricks": [
                {
                    "name": brick.name,
                    "version": brick.version,
                    "source": brick.source,
                    "category": brick.category,
                }
                for brick in self.resolution.bricks
            ],
            "variables": redacted_variables(self),
            "counts": counts,
            "files": [
                {
                    "path": action.path,
                    "action": action.action,
                    "brick": action.source_brick,
                    "sha256": action.sha256,
                    "mode": oct(action.mode),
                    "size": len(action.content),
                }
                for action in self.actions
            ],
            "notes": list(self.notes),
        }

    def diff(self, target: Path | None = None) -> str:
        return render_diff(self, target if target is not None else self.target)


def build_plan(
    spec: ProjectSpec,
    registry: Registry,
    *,
    renderer: Renderer | None = None,
) -> Plan:
    """Resolve, render, and classify everything ``spec`` would generate."""
    _validate_spec(spec)
    preset = registry.get_preset(spec.preset) if spec.preset else None
    requested: list[str] = []
    if preset is not None:
        requested.extend(preset.bricks)
    for name in spec.bricks:
        if name not in requested:
            requested.append(name)
    if not requested:
        raise ValidationError(
            "no bricks selected: pass a preset or at least one brick"
        )

    resolution = resolve(requested, registry)
    resolved = build_context(spec, resolution.bricks, preset)
    context = resolved.context
    notes: list[str] = [*resolution.notes, *resolved.notes]

    render = renderer if renderer is not None else Renderer()
    by_path: dict[str, FileAction] = {}
    conflicts: list[str] = []
    for brick in resolution.bricks:
        for rendered in render.render_brick(brick, context):
            sha = hashlib.sha256(rendered.content).hexdigest()
            existing = by_path.get(rendered.path)
            if existing is not None:
                if existing.sha256 == sha:
                    notes.append(
                        f"{rendered.path}: identical content from bricks "
                        f"{existing.source_brick!r} and {brick.name!r}; "
                        "keeping one copy"
                    )
                    continue
                conflicts.append(
                    f"{rendered.path}: bricks {existing.source_brick!r} and "
                    f"{brick.name!r} generate different content for the same path"
                )
                continue
            by_path[rendered.path] = FileAction(
                path=rendered.path,
                action="create",  # classified against the target below
                content=rendered.content,
                sha256=sha,
                source_brick=brick.name,
                mode=0o755 if rendered.executable else 0o644,
            )
    if conflicts:
        raise ConflictError(
            "duplicate output paths with different content: "
            + "; ".join(conflicts)
        )

    target = spec.target
    actions = tuple(
        _classify(action, target)
        for action in sorted(by_path.values(), key=lambda a: a.path)
    )
    return Plan(
        spec=spec,
        resolution=resolution,
        context=context,
        actions=actions,
        notes=tuple(notes),
        target=target,
        secret_variables=resolved.secret_names,
    )



def _validate_spec(spec: ProjectSpec) -> None:
    name = spec.name
    if not name or not name.strip():
        raise ValidationError("project name must not be empty")
    if name.strip() in (".", "..") or "/" in name or "\\" in name:
        raise ValidationError(
            f"project name {name!r} must be a single directory name, "
            "not a path; use target_dir/output for the location"
        )


def _classify(action: FileAction, target: Path) -> FileAction:
    destination = target / action.path
    if destination.is_dir():
        kind: ActionKind = "skip"
    elif not destination.exists():
        kind = "create"
    elif destination.is_file() and _file_sha(destination) == action.sha256:
        kind = "unchanged"
    else:
        kind = "overwrite"
    if kind == action.action:
        return action
    return replace(action, action=kind)


def _file_sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def render_diff(plan: Plan, target: Path) -> str:
    """Unified diff of the plan against the current target contents."""
    chunks: list[str] = []
    for action in plan.actions:
        if action.action == "unchanged":
            continue
        destination = Path(target) / action.path
        if action.action == "skip":
            chunks.append(
                f"# {action.path}: skipped (a directory exists at this path)\n"
            )
            continue
        old_bytes = destination.read_bytes() if destination.is_file() else b""
        if _is_binary(old_bytes) or _is_binary(action.content):
            if old_bytes != action.content:
                chunks.append(
                    f"Binary files a/{action.path} and b/{action.path} differ\n"
                )
            continue
        old_lines = old_bytes.decode("utf-8", errors="replace").splitlines(
            keepends=True
        )
        new_lines = action.content.decode("utf-8", errors="replace").splitlines(
            keepends=True
        )
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{action.path}" if old_bytes else "/dev/null",
            tofile=f"b/{action.path}",
        )
        text = "".join(
            line if line.endswith("\n") else line + "\n" for line in diff
        )
        if text:
            chunks.append(text)
    return "".join(chunks)


def _is_binary(content: bytes) -> bool:
    if b"\x00" in content:
        return True
    try:
        content.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False
