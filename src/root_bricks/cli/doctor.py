"""Environment and project health checks (``root-bricks doctor``).

Checks: Python version, jinja2/pyyaml importability, git/node/docker on
PATH (warnings only — generated projects need them, root_bricks itself
does not), the builtin brick registry loading and validating, the config
directory being writable, and — for a project directory — its manifest
being readable and every lockfile hash still matching the file on disk.

A check is ``ok``, ``warn`` or ``fail``.  The report is ``ok`` (and the CLI
exits 0) unless something actually fails.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import platform
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from root_bricks import __version__

from .config import config_path

Status = Literal["ok", "warn", "fail"]


@dataclass(frozen=True)
class Check:
    """One doctor check result."""

    name: str
    status: Status
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable view of this check."""
        return {"name": self.name, "status": self.status, "detail": self.detail}


@dataclass
class DoctorReport:
    """The full set of doctor checks for one run."""

    checks: list[Check] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True unless at least one check failed (warnings are fine)."""
        return all(check.status != "fail" for check in self.checks)

    @property
    def warnings(self) -> int:
        """Number of checks with ``warn`` status."""
        return sum(1 for check in self.checks if check.status == "warn")

    @property
    def failures(self) -> int:
        """Number of checks with ``fail`` status."""
        return sum(1 for check in self.checks if check.status == "fail")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable view of the report."""
        return {
            "ok": self.ok,
            "warnings": self.warnings,
            "failures": self.failures,
            "checks": [check.to_dict() for check in self.checks],
        }

    def render(self) -> str:
        """Render the report as human-readable text."""
        lines = [f"root-bricks {__version__} — toolchain check", ""]
        width = max((len(check.name) for check in self.checks), default=0)
        for check in self.checks:
            mark = {"ok": "ok  ", "warn": "warn", "fail": "FAIL"}[check.status]
            lines.append(f"  [{mark}] {check.name:<{width}}  {check.detail}".rstrip())
        lines.append("")
        if self.failures:
            lines.append(
                f"{self.failures} check(s) failed, {self.warnings} warning(s). "
                "Fix the failures above and re-run: root-bricks doctor"
            )
        elif self.warnings:
            lines.append(
                f"All required checks passed ({self.warnings} warning(s) — "
                "optional tools some generated projects need)."
            )
        else:
            lines.append("All checks passed.")
        return "\n".join(lines)


def _python_check() -> Check:
    version = sys.version_info
    detail = f"{platform.python_version()} on {platform.system()}"
    if version >= (3, 10):
        return Check("Python >= 3.10", "ok", detail)
    return Check("Python >= 3.10", "fail", f"{detail} — root_bricks needs 3.10+")


def _import_check(module: str, label: str) -> Check:
    try:
        imported = importlib.import_module(module)
    except ImportError as exc:
        return Check(label, "fail", f"not importable ({exc}); reinstall root_bricks")
    version = getattr(imported, "__version__", "")
    detail = f"{label} {version}".strip()
    return Check(label, "ok", detail)


def _tool_check(tool: str, needed_for: str) -> Check:
    found = shutil.which(tool)
    if found:
        return Check(tool, "ok", found)
    return Check(tool, "warn", f"not found on PATH (needed for {needed_for})")


def _registry_check() -> Check:
    """Builtin registry loads and every builtin brick validates."""
    try:
        registry_module = importlib.import_module("root_bricks.registry.registry")
    except ImportError:
        return Check(
            "Builtin brick registry",
            "warn",
            "v3 registry not available in this build; legacy templates still work",
        )
    try:
        registry = registry_module.Registry()
        bricks = tuple(registry.all())
    except Exception as exc:  # a broken builtin brick is a real failure
        return Check("Builtin brick registry", "fail", f"failed to load: {exc}")
    if not bricks:
        return Check("Builtin brick registry", "warn", "no builtin bricks found")
    problems: list[str] = []
    validate = _brick_validator()
    for brick in bricks:
        if validate is None:
            break
        try:
            validate(Path(brick.path))
        except Exception as exc:
            problems.append(f"{brick.name}: {exc}")
    if problems:
        shown = "; ".join(problems[:3])
        extra = f" (+{len(problems) - 3} more)" if len(problems) > 3 else ""
        return Check(
            "Builtin brick registry",
            "fail",
            f"{len(problems)} brick(s) invalid: {shown}{extra}",
        )
    names = ", ".join(sorted(str(brick.name) for brick in bricks))
    return Check(
        "Builtin brick registry", "ok", f"{len(bricks)} bricks valid ({names})"
    )


def _brick_validator() -> Any:
    """Return ``api.validate_brick``/``loader.load_brick`` if available."""
    try:
        api = importlib.import_module("root_bricks.api")
        validate = getattr(api, "validate_brick", None)
        if callable(validate):
            return validate
    except ImportError:
        pass
    try:
        loader = importlib.import_module("root_bricks.registry.loader")
        load_brick = getattr(loader, "load_brick", None)
        if callable(load_brick):
            return lambda path: load_brick(path, "builtin")
    except ImportError:
        pass
    return None


def _config_dir_check() -> Check:
    directory = config_path().parent
    probe = directory
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    if os.access(probe, os.W_OK):
        suffix = "" if directory.exists() else " (will be created on first save)"
        return Check("Config directory writable", "ok", f"{directory}{suffix}")
    return Check("Config directory writable", "fail", f"{directory} is not writable")


def lockfile_entries(data: Any) -> list[dict[str, Any]]:
    """Normalise lockfile JSON into a list of {path, sha256, ...} dicts.

    Accepts the contract shape (a mapping with a ``files`` list), a bare
    list of entries, or a mapping of path -> entry/hash.
    """
    if isinstance(data, dict) and isinstance(data.get("files"), list):
        return [entry for entry in data["files"] if isinstance(entry, dict)]
    if isinstance(data, list):
        return [entry for entry in data if isinstance(entry, dict)]
    if isinstance(data, dict):
        entries: list[dict[str, Any]] = []
        for path, value in data.items():
            if isinstance(value, dict):
                entries.append({"path": path, **value})
            elif isinstance(value, str):
                entries.append({"path": path, "sha256": value})
        return entries
    return []


def project_checks(target: Path) -> list[Check]:
    """Manifest + lockfile-hash checks for a generated v3 project."""
    checks: list[Check] = []
    meta_dir = target / ".root-bricks"
    manifest_path = meta_dir / "manifest.json"
    if not manifest_path.is_file():
        checks.append(
            Check(
                "Project manifest",
                "fail",
                f"no {manifest_path} — not a root_bricks v3 project",
            )
        )
        return checks
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        checks.append(Check("Project manifest", "fail", f"unreadable: {exc}"))
        return checks
    name = manifest.get("project_name") or manifest.get("name") or target.name
    bricks = manifest.get("bricks") or []
    checks.append(
        Check(
            "Project manifest",
            "ok",
            f"{name} ({len(bricks)} bricks, root_bricks "
            f"{manifest.get('root_bricks_version', '?')})",
        )
    )

    lock_path = meta_dir / "lock.json"
    if not lock_path.is_file():
        checks.append(Check("Lockfile hashes", "warn", f"no {lock_path}"))
        return checks
    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        checks.append(Check("Lockfile hashes", "fail", f"unreadable: {exc}"))
        return checks
    entries = lockfile_entries(lock)
    mismatched: list[str] = []
    for entry in entries:
        rel = str(entry.get("path", ""))
        expected = str(entry.get("sha256", ""))
        file_path = target / rel
        if not rel or not expected:
            continue
        if not file_path.is_file():
            mismatched.append(f"{rel} (missing)")
            continue
        digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
        if digest != expected:
            mismatched.append(f"{rel} (modified)")
    if mismatched:
        shown = ", ".join(mismatched[:5])
        extra = f" (+{len(mismatched) - 5} more)" if len(mismatched) > 5 else ""
        checks.append(
            Check(
                "Lockfile hashes",
                "fail",
                f"{len(mismatched)}/{len(entries)} files differ: {shown}{extra}",
            )
        )
    else:
        checks.append(
            Check("Lockfile hashes", "ok", f"{len(entries)} files match the lockfile")
        )
    return checks


def run_doctor(target: Path | None = None) -> DoctorReport:
    """Run all doctor checks, plus project checks when ``target`` is given."""
    checks = [
        _python_check(),
        _import_check("jinja2", "jinja2"),
        _import_check("yaml", "pyyaml"),
        _tool_check("git", "--git init and version control"),
        _tool_check("node", "express / react-vite bricks"),
        _tool_check("docker", "docker brick / docker compose"),
        _registry_check(),
        _config_dir_check(),
    ]
    if target is not None:
        checks.extend(project_checks(Path(target)))
    return DoctorReport(checks=checks)
