"""Shared cross-platform filename and relative-path validators.

Enforces Windows filename rules (reserved device names, illegal characters,
trailing dots/spaces, drive letters, and backslashes) uniformly on Linux,
macOS, and Windows so generated projects stay portable everywhere.
"""

from __future__ import annotations

from pathlib import PureWindowsPath

__all__ = [
    "WINDOWS_RESERVED_NAMES",
    "validate_conditional_path",
    "validate_path_segment",
    "validate_project_name",
]

WINDOWS_RESERVED_NAMES: frozenset[str] = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
_INVALID_SEGMENT_CHARS: frozenset[str] = frozenset('<>:"/\\|?*')


def _check_segment_rules(value: str, label: str) -> str | None:
    """Return an error reason string if ``value`` is unsafe, else ``None``."""
    if not value or not value.strip():
        return f"{label} must not be empty"
    if value in (".", "..") or value.strip() in (".", ".."):
        return f"{label} {value!r} must not be '.' or '..'"
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        return f"{label} {value!r} contains control characters"
    if value.endswith((".", " ")):
        return (
            f"{label} {value!r} must not end with a dot or space "
            "(Windows strips them)"
        )
    if value != value.lstrip():
        return f"{label} {value!r} must not start with whitespace"
    bad = sorted(_INVALID_SEGMENT_CHARS & set(value))
    if bad:
        return (
            f"{label} {value!r} contains character(s) {' '.join(bad)} "
            "not allowed on Windows"
        )
    if value.split(".", 1)[0].upper() in WINDOWS_RESERVED_NAMES:
        return f"{label} {value!r} is a reserved Windows device name"
    return None


def validate_project_name(name: str) -> str | None:
    """Validate a single project directory name across all OSes.

    Returns an error message string if invalid, or ``None`` if valid.
    """
    if not name or not name.strip():
        return "project name must not be empty"
    if "/" in name or "\\" in name or name.strip() in (".", ".."):
        return (
            f"project name {name!r} must be a single directory name, "
            "not a path; use target_dir/output for the location"
        )
    return _check_segment_rules(name, "project name")


def validate_path_segment(segment: str) -> str | None:
    """Validate a single rendered relative output path segment across all OSes."""
    return _check_segment_rules(segment, "output path segment")


def validate_conditional_path(cond_path: str) -> str | None:
    """Validate a ``[[conditional]]`` path/glob from ``brick.toml``."""
    if not cond_path or not cond_path.strip():
        return "path must be a non-empty string"
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in cond_path):
        return f"path {cond_path!r} contains control characters"
    if "\\" in cond_path:
        return f"path {cond_path!r} must use forward slashes ('/')"
    if ":" in cond_path:
        return f"path {cond_path!r} must not contain ':'"
    if cond_path.startswith("/") or PureWindowsPath(cond_path).is_absolute():
        return f"path {cond_path!r} must be relative and stay inside the project"
    parts = cond_path.split("/")
    if ".." in parts:
        return f"path {cond_path!r} must be relative and stay inside the project"
    return None
