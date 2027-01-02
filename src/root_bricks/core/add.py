"""Additive brick composition for existing ``.root-bricks/`` projects.

Builds on :func:`root_bricks.core.plan.build_plan` and
:func:`root_bricks.core.apply.apply_plan` while handling the subtle cases of
re-applying onto an existing generated directory:

- strips redacted ``"***"`` secret placeholders loaded from ``manifest.json``
  so secrets are never overwritten with literal asterisks;
- strips :data:`DERIVED_VARIABLES` loaded from ``manifest.json`` so ports,
  ``api_base_url``, and ``cors_origins`` re-derive cleanly when a new brick
  (e.g. a frontend or ML service) is added;
- detects orphaned managed files dropped by flipped conditionals (e.g. adding
  a database brick to a memory-only Express app) and deletes them only when
  ``prune=True`` (never touching user-modified orphans unless ``force=True``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ..errors import BrickNotFoundError, ValidationError
from .apply import apply_plan
from .manifest import managed_hashes, read_manifest
from .model import ProjectSpec
from .plan import Plan, build_plan
from .variables import DERIVED_VARIABLES, INTERNAL_CONTEXT_KEYS

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ..registry.registry import Registry

__all__ = ["AddResult", "add_bricks", "reconstruct_answers"]

_REDACTED_MARKER = "***"


@dataclass(frozen=True)
class AddResult:
    """Outcome of :func:`add_bricks` (both dry-run and applied)."""

    target: Path
    project_name: str
    preset: str | None
    existing_bricks: tuple[str, ...]
    requested_bricks: tuple[str, ...]
    added_bricks: tuple[str, ...]
    resolved_bricks: tuple[str, ...]
    plan: Plan
    dry_run: bool
    applied: bool
    written: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    pruned: tuple[str, ...] = ()
    orphaned: tuple[str, ...] = ()
    orphaned_modified: tuple[str, ...] = ()
    manifest_path: Path | None = None
    lockfile_path: Path | None = None
    hooks_run: tuple[str, ...] = ()
    skipped_hooks: int = 0
    notes: tuple[str, ...] = ()

    def to_dict(self, *, include_diff: bool = False) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "command": "add",
            "target": str(self.target),
            "project_name": self.project_name,
            "preset": self.preset,
            "existing_bricks": list(self.existing_bricks),
            "requested_bricks": list(self.requested_bricks),
            "added_bricks": list(self.added_bricks),
            "resolved_bricks": list(self.resolved_bricks),
            "dry_run": self.dry_run,
            "applied": self.applied,
            "written": list(self.written),
            "skipped": list(self.skipped),
            "pruned": list(self.pruned),
            "orphaned": list(self.orphaned),
            "orphaned_modified": list(self.orphaned_modified),
            "manifest_path": str(self.manifest_path) if self.manifest_path else None,
            "lockfile_path": str(self.lockfile_path) if self.lockfile_path else None,
            "hooks_run": list(self.hooks_run),
            "skipped_hooks": self.skipped_hooks,
            "notes": list(self.notes),
        }
        if self.dry_run:
            summary = self.plan.summary()
            payload["counts"] = summary["counts"]
            payload["files"] = summary["files"]
        if include_diff:
            payload["diff"] = self.plan.diff()
        return payload


def reconstruct_answers(
    manifest: Mapping[str, Any],
    *,
    secret_names: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Return replayable user variables from ``manifest.json``.

    Drops internal keys, derived keys (so they re-derive cleanly when bricks
    change), and redacted ``"***"`` secret placeholders.
    """
    raw = manifest.get("variables")
    if not isinstance(raw, Mapping):
        return {}
    derived = frozenset(DERIVED_VARIABLES)
    cleaned: dict[str, Any] = {}
    for key, value in raw.items():
        if not isinstance(key, str):
            continue
        if key in INTERNAL_CONTEXT_KEYS or key in derived:
            continue
        if value == _REDACTED_MARKER and key in secret_names:
            continue
        cleaned[key] = value
    return cleaned


def _dedup(items: Sequence[str]) -> tuple[str, ...]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return tuple(ordered)


def _known_secret_names(brick_names: Sequence[str], registry: Registry) -> frozenset[str]:
    secrets: set[str] = set()
    for name in brick_names:
        if name not in registry:
            continue
        brick = registry.get(name)
        for var in brick.variables:
            if var.secret:
                secrets.add(var.name)
    return frozenset(secrets)


def _detect_orphans(
    target: Path, prev_hashes: Mapping[str, str], plan: Plan
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Classify previously managed paths missing from ``plan``."""
    from .manifest import hash_file

    resolved_target = target.resolve()
    new_paths = {action.path for action in plan.actions}
    managed_orphans: list[str] = []
    modified_orphans: list[str] = []
    for rel_path in sorted(set(prev_hashes) - new_paths):
        raw = target / rel_path
        if raw.is_symlink():
            # Never follow symlinks out of target; treat as user-modified.
            modified_orphans.append(rel_path)
            continue
        try:
            resolved = raw.resolve()
            resolved.relative_to(resolved_target)
        except (OSError, ValueError):
            continue
        if not resolved.is_file():
            continue
        if hash_file(resolved) == prev_hashes[rel_path]:
            managed_orphans.append(rel_path)
        else:
            modified_orphans.append(rel_path)
    return tuple(managed_orphans), tuple(modified_orphans)


def _prune_paths(target: Path, rel_paths: Sequence[str]) -> tuple[str, ...]:
    """Delete ``rel_paths`` inside ``target`` without following symlinks."""
    resolved_target = target.resolve()
    removed: list[str] = []
    parents: set[Path] = set()
    for rel in rel_paths:
        raw = target / rel
        try:
            # Check parent containment so we unlink the link itself, not its target.
            parent_resolved = raw.parent.resolve()
            parent_resolved.relative_to(resolved_target)
        except (OSError, ValueError):
            continue
        if raw.is_symlink():
            raw.unlink()
            removed.append(rel)
            parents.add(parent_resolved)
            continue
        try:
            full = raw.resolve()
            full.relative_to(resolved_target)
        except (OSError, ValueError):
            continue
        if full.is_file():
            full.unlink()
            removed.append(rel)
            parents.add(full.parent)
    for directory in sorted(parents, key=lambda p: len(p.parts), reverse=True):
        cursor = directory
        while cursor != resolved_target and cursor.parent != cursor:
            try:
                cursor.relative_to(resolved_target)
                cursor.rmdir()
            except (OSError, ValueError):
                break
            cursor = cursor.parent
    return tuple(removed)


def add_bricks(
    target: Path,
    bricks: Sequence[str],
    *,
    variables: Mapping[str, Any] | None = None,
    answers: Mapping[str, Any] | None = None,
    dry_run: bool = False,
    force: bool = False,
    run_hooks: bool = False,
    prune: bool = False,
    registry: Registry,
) -> AddResult:
    """Add one or more bricks into an existing v3 project directory."""
    from .graph import resolve

    if not bricks:
        raise ValidationError("specify at least one brick to add")
    resolved_target = Path(target).resolve()
    manifest = read_manifest(resolved_target)
    if manifest is None:
        raise ValidationError(
            f"{resolved_target}: missing .root-bricks/manifest.json; "
            "use `root-bricks create` for a new project"
        )

    preset_names = {p.name for p in registry.presets()}
    for name in bricks:
        if name not in registry:
            hint = (
                f" (note: {name!r} is a preset; pass individual brick names instead)"
                if name in preset_names
                else ""
            )
            raise BrickNotFoundError(f"unknown brick {name!r}{hint}")

    raw_bricks = manifest.get("bricks")
    existing = tuple(
        str(entry["name"])
        for entry in (raw_bricks if isinstance(raw_bricks, list) else [])
        if isinstance(entry, Mapping) and "name" in entry
    )
    project_name = str(manifest.get("project_name") or resolved_target.name)
    raw_preset = manifest.get("preset")
    preset = str(raw_preset) if isinstance(raw_preset, str) and raw_preset else None
    notes: list[str] = []
    if preset is not None and preset not in preset_names:
        notes.append(f"recorded preset {preset!r} is no longer in registry; ignoring")
        preset = None

    requested = _dedup(tuple(bricks))
    combined = _dedup((*existing, *requested))
    added = tuple(b for b in requested if b not in existing)

    # Resolve transitive dependencies first so secret vars declared on pulled-in
    # dependencies are also protected from "***" placeholder replay.
    transitive_names = tuple(b.name for b in resolve(combined, registry).bricks)
    secrets = _known_secret_names(transitive_names, registry)
    base_answers = reconstruct_answers(manifest, secret_names=secrets)
    merged_answers = {**base_answers, **dict(answers or {})}

    spec = ProjectSpec(
        name=project_name,
        bricks=combined,
        preset=preset,
        variables=dict(variables or {}),
        answers=merged_answers,
        target_dir=resolved_target,
    )
    plan = build_plan(spec, registry)
    prev_hashes = managed_hashes(resolved_target)
    managed_orphans, modified_orphans = _detect_orphans(
        resolved_target, prev_hashes, plan
    )
    all_orphans = tuple(sorted((*managed_orphans, *modified_orphans)))
    if all_orphans and not prune:
        notes.append(
            f"{len(all_orphans)} previously managed file(s) are no longer in the "
            "plan (untracked after apply; pass --prune during this add or delete "
            "them manually)"
        )
    if modified_orphans and not force:
        notes.append(
            f"{len(modified_orphans)} orphaned file(s) were modified by the user "
            "and will not be pruned without --force"
        )

    if dry_run:
        return AddResult(
            target=resolved_target,
            project_name=project_name,
            preset=preset,
            existing_bricks=existing,
            requested_bricks=requested,
            added_bricks=added,
            resolved_bricks=plan.bricks,
            plan=plan,
            dry_run=True,
            applied=False,
            orphaned=all_orphans,
            orphaned_modified=modified_orphans,
            notes=tuple((*plan.notes, *notes)),
        )

    # True idempotent no-op: avoid rewriting metadata or re-running hooks when
    # no bricks were added, every action is unchanged, and nothing is pruned.
    prune_targets = (
        (*managed_orphans, *modified_orphans) if force else managed_orphans
    )
    all_unchanged = all(action.action == "unchanged" for action in plan.actions)
    if not added and all_unchanged and (not prune or not prune_targets):
        return AddResult(
            target=resolved_target,
            project_name=project_name,
            preset=preset,
            existing_bricks=existing,
            requested_bricks=requested,
            added_bricks=(),
            resolved_bricks=plan.bricks,
            plan=plan,
            dry_run=False,
            applied=False,
            skipped=tuple(a.path for a in plan.actions),
            orphaned=all_orphans,
            orphaned_modified=modified_orphans,
            notes=tuple((*plan.notes, *notes)),
        )

    applied_result = apply_plan(plan, force=force, run_hooks=run_hooks)
    if applied_result.skipped_hooks:
        notes.append(
            f"skipped {applied_result.skipped_hooks} post_apply hook(s); "
            "pass --allow-hooks to run trusted brick hooks"
        )
    pruned: tuple[str, ...] = ()
    if prune:
        pruned = _prune_paths(resolved_target, prune_targets)

    return AddResult(
        target=resolved_target,
        project_name=project_name,
        preset=preset,
        existing_bricks=existing,
        requested_bricks=requested,
        added_bricks=added,
        resolved_bricks=plan.bricks,
        plan=plan,
        dry_run=False,
        applied=True,
        written=applied_result.written,
        skipped=applied_result.skipped,
        pruned=pruned,
        orphaned=all_orphans,
        orphaned_modified=modified_orphans,
        manifest_path=applied_result.manifest_path,
        lockfile_path=applied_result.lockfile_path,
        hooks_run=applied_result.hooks_run,
        skipped_hooks=applied_result.skipped_hooks,
        notes=tuple((*plan.notes, *notes)),
    )
