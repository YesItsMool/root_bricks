"""Transactional plan application with backup and rollback.

Semantics:

- refuses to overwrite a differing existing file unless ``force`` is set
  or the file is *managed* (its current hash matches the lockfile, so
  root_bricks wrote it and the user has not edited it since);
- backs up every file it is about to overwrite, writes all files, then
  writes manifest + lockfile last;
- on any write failure, restores backups, deletes files it created,
  removes directories it created, and raises :class:`ApplyError`;
- runs ``post_apply`` hooks after a successful write only when
  ``run_hooks=True`` (explicit opt-in); otherwise records the count in
  ``ApplyResult.skipped_hooks``. A hook failure raises :class:`ApplyError`
  but the generated files stay (the error message and ``error.result`` say
  exactly what was written).
"""

from __future__ import annotations

import contextlib
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ..errors import ApplyError
from .hooks import collect_hooks
from .hooks import run_hooks as _run_hooks
from .manifest import (
    hash_file,
    lockfile_path,
    managed_hashes,
    manifest_path,
    write_metadata,
)

if TYPE_CHECKING:
    from .plan import FileAction, Plan

__all__ = ["ApplyResult", "apply_plan"]


@dataclass
class ApplyResult:
    target: Path
    written: tuple[str, ...]
    skipped: tuple[str, ...]
    manifest_path: Path
    hooks_run: tuple[str, ...] = ()
    lockfile_path: Path | None = None
    bricks: tuple[str, ...] = ()
    skipped_hooks: int = 0


def apply_plan(
    plan: Plan,
    *,
    force: bool = False,
    run_hooks: bool = False,
) -> ApplyResult:
    """Apply ``plan`` to ``plan.target`` transactionally."""
    hooks_enabled = run_hooks
    target = Path(plan.target)
    _preflight(plan, target, force=force)

    backup_dir = Path(tempfile.mkdtemp(prefix="root-bricks-backup-"))
    created_files: list[Path] = []
    created_dirs: list[Path] = []
    backed_up: list[tuple[Path, Path]] = []  # (original, backup copy)
    written: list[str] = []
    skipped: list[str] = []
    try:
        _ensure_dir(target, created_dirs)
        for action in plan.actions:
            if action.action == "unchanged":
                skipped.append(action.path)
                continue
            destination = target / action.path
            _ensure_dir(destination.parent, created_dirs)
            if destination.exists():
                backup = backup_dir / action.path
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup)
                backed_up.append((destination, backup))
            else:
                created_files.append(destination)
            _write_file(destination, action)
            written.append(action.path)
        # Metadata last, still inside the transaction.
        for meta_path in (manifest_path(target), lockfile_path(target)):
            if meta_path.exists():
                backup = backup_dir / meta_path.relative_to(target)
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(meta_path, backup)
                backed_up.append((meta_path, backup))
            else:
                created_files.append(meta_path)
        manifest, lockfile = write_metadata(plan, target)
    except Exception as exc:
        rollback_problems = _rollback(created_files, backed_up, created_dirs)
        message = f"failed to apply plan to {target}: {exc}; rolled back"
        if rollback_problems:
            message += "; rollback problems: " + "; ".join(rollback_problems)
        raise ApplyError(message) from exc
    finally:
        shutil.rmtree(backup_dir, ignore_errors=True)

    result = ApplyResult(
        target=target,
        written=tuple(written),
        skipped=tuple(skipped),
        manifest_path=manifest,
        lockfile_path=lockfile,
        bricks=plan.bricks,
    )
    if hooks_enabled:
        try:
            result.hooks_run = _run_hooks(
                plan.resolution.bricks, target, "post_apply"
            )
        except ApplyError as exc:
            raise ApplyError(
                f"{exc} (generated files were written to {target} and remain "
                "in place; fix the hook and re-run, or omit --allow-hooks / "
                "pass --no-hooks)",
                result=result,
            ) from exc
    else:
        result.skipped_hooks = len(collect_hooks(plan.resolution.bricks, "post_apply"))
    return result


def _preflight(plan: Plan, target: Path, *, force: bool) -> None:
    if target.exists() and not target.is_dir():
        raise ApplyError(f"target {target} exists and is not a directory")
    blockers: list[str] = []
    hashes = managed_hashes(target) if target.is_dir() else {}
    for action in plan.actions:
        destination = target / action.path
        if action.action == "skip" or destination.is_dir():
            blockers.append(
                f"{action.path}: a directory exists where a file should be written"
            )
            continue
        # A parent component that is a file can never be written through.
        parent = destination.parent
        while parent != target and parent.parent != parent:
            if parent.exists() and not parent.is_dir():
                blockers.append(
                    f"{action.path}: {parent.relative_to(target)} exists "
                    "and is not a directory"
                )
                break
            parent = parent.parent
        if action.action == "overwrite" and not force:
            recorded = hashes.get(action.path)
            managed = (
                recorded is not None
                and destination.is_file()
                and hash_file(destination) == recorded
            )
            if not managed:
                blockers.append(
                    f"{action.path}: exists with different content and is not "
                    "managed by root_bricks (use --force to overwrite)"
                )
    if blockers:
        raise ApplyError(
            "refusing to apply plan:\n  - " + "\n  - ".join(blockers)
        )


def _ensure_dir(directory: Path, created_dirs: list[Path]) -> None:
    if directory.is_dir():
        return
    missing: list[Path] = []
    cursor = directory
    while not cursor.exists():
        missing.append(cursor)
        if cursor.parent == cursor:
            break
        cursor = cursor.parent
    directory.mkdir(parents=True, exist_ok=True)
    created_dirs.extend(reversed(missing))


def _write_file(destination: Path, action: FileAction) -> None:
    # Write via a temp sibling + replace so a crash never leaves a
    # half-written file at the destination.
    tmp = destination.with_name(destination.name + ".root-bricks-tmp")
    try:
        tmp.write_bytes(action.content)
        os.replace(tmp, destination)
    finally:
        if tmp.exists():
            tmp.unlink()
    # Mode bits are best-effort on non-POSIX filesystems.
    with contextlib.suppress(OSError):
        os.chmod(destination, action.mode)


def _rollback(
    created_files: list[Path],
    backed_up: list[tuple[Path, Path]],
    created_dirs: list[Path],
) -> list[str]:
    problems: list[str] = []
    for created in created_files:
        try:
            if created.is_file() or created.is_symlink():
                created.unlink()
        except OSError as exc:
            problems.append(f"could not delete created file {created}: {exc}")
    for original, backup in backed_up:
        try:
            original.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup, original)
        except OSError as exc:
            problems.append(f"could not restore {original}: {exc}")
    for directory in sorted(created_dirs, key=lambda p: len(p.parts), reverse=True):
        with contextlib.suppress(OSError):
            directory.rmdir()  # only succeeds when empty
    return problems
