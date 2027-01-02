"""Project metadata: ``.root-bricks/manifest.json`` and ``lock.json``.

The manifest records what was generated (project, preset, bricks,
variables with secrets redacted). The lockfile records the sha256 of
every generated file, which is how later applies tell managed files
(safe to overwrite) from user-edited ones.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .. import __version__ as _root_bricks_version
from ..errors import ValidationError
from .variables import INTERNAL_CONTEXT_KEYS

if TYPE_CHECKING:
    from .plan import Plan

__all__ = [
    "LOCKFILE_NAME",
    "MANIFEST_DIR",
    "MANIFEST_NAME",
    "SCHEMA_VERSION",
    "hash_bytes",
    "hash_file",
    "is_managed_file",
    "lockfile_path",
    "managed_hashes",
    "manifest_path",
    "read_lockfile",
    "read_manifest",
    "redacted_variables",
    "write_lockfile",
    "write_manifest",
    "write_metadata",
]

MANIFEST_DIR = ".root-bricks"
MANIFEST_NAME = "manifest.json"
LOCKFILE_NAME = "lock.json"
SCHEMA_VERSION = 1


def manifest_path(target: Path) -> Path:
    return Path(target) / MANIFEST_DIR / MANIFEST_NAME


def lockfile_path(target: Path) -> Path:
    return Path(target) / MANIFEST_DIR / LOCKFILE_NAME


def hash_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def redacted_variables(plan: Plan) -> dict[str, Any]:
    """Plan context minus internal keys, secrets masked, JSON-safe."""
    result: dict[str, Any] = {}
    for name in sorted(plan.context):
        if name in INTERNAL_CONTEXT_KEYS:
            continue
        if name in plan.secret_variables:
            result[name] = "***"
        else:
            result[name] = _json_safe(plan.context[name])
    return result


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_json_safe(item) for item in sorted(value, key=repr)]
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    return str(value)


def build_manifest(plan: Plan, *, existing: dict[str, Any] | None = None) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    created_at = now
    if existing and isinstance(existing.get("created_at"), str):
        created_at = existing["created_at"]
    return {
        "schema_version": SCHEMA_VERSION,
        "project_name": plan.context.get("project_name", plan.spec.name),
        "preset": plan.context.get("preset"),
        "bricks": [
            {"name": brick.name, "version": brick.version, "source": brick.source}
            for brick in plan.resolution.bricks
        ],
        "variables": redacted_variables(plan),
        "created_at": created_at,
        "updated_at": now,
        "root_bricks_version": _root_bricks_version,
    }


def build_lockfile(plan: Plan) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "root_bricks_version": _root_bricks_version,
        "bricks": {
            brick.name: brick.version for brick in plan.resolution.bricks
        },
        "files": [
            {
                "path": action.path,
                "sha256": action.sha256,
                "brick": action.source_brick,
                "mode": oct(action.mode),
            }
            for action in sorted(plan.actions, key=lambda a: a.path)
            if action.action != "skip"
        ],
    }


def write_manifest(plan: Plan, target: Path) -> Path:
    path = manifest_path(target)
    existing = read_manifest(target)
    _write_json_atomic(path, build_manifest(plan, existing=existing))
    return path


def write_lockfile(plan: Plan, target: Path) -> Path:
    path = lockfile_path(target)
    _write_json_atomic(path, build_lockfile(plan))
    return path


def write_metadata(plan: Plan, target: Path) -> tuple[Path, Path]:
    """Write manifest then lockfile; returns ``(manifest, lockfile)``."""
    manifest = write_manifest(plan, target)
    lockfile = write_lockfile(plan, target)
    return manifest, lockfile


def read_manifest(target: Path) -> dict[str, Any] | None:
    """Parsed manifest, or ``None`` when the project has none.

    Raises :class:`ValidationError` when the file exists but is corrupt.
    """
    return _read_json(manifest_path(target))


def read_lockfile(target: Path) -> dict[str, Any] | None:
    return _read_json(lockfile_path(target))


def managed_hashes(target: Path) -> dict[str, str]:
    """Map of managed relative path -> sha256 recorded in the lockfile."""
    lock = read_lockfile(target)
    if not lock:
        return {}
    hashes: dict[str, str] = {}
    files = lock.get("files")
    if isinstance(files, list):
        for entry in files:
            if isinstance(entry, dict):
                path = entry.get("path")
                sha = entry.get("sha256")
                if isinstance(path, str) and isinstance(sha, str):
                    hashes[path] = sha
    return hashes


def is_managed_file(
    target: Path,
    rel_path: str,
    *,
    lockfile: dict[str, Any] | None = None,
) -> bool:
    """True when ``target/rel_path`` exists and matches the lockfile hash,
    i.e. root_bricks wrote it and the user has not edited it since."""
    if lockfile is None:
        hashes = managed_hashes(target)
    else:
        hashes = {}
        files = lockfile.get("files")
        if isinstance(files, list):
            for entry in files:
                if isinstance(entry, dict) and isinstance(entry.get("path"), str):
                    sha = entry.get("sha256")
                    if isinstance(sha, str):
                        hashes[entry["path"]] = sha
    expected = hashes.get(rel_path)
    if expected is None:
        return False
    candidate = Path(target) / rel_path
    return candidate.is_file() and hash_file(candidate) == expected


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"{path}: unreadable metadata: {exc}") from exc
    if not isinstance(data, dict):
        raise ValidationError(f"{path}: expected a JSON object")
    return data


def _write_json_atomic(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    try:
        tmp.write_text(
            json.dumps(data, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
