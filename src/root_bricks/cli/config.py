"""User configuration for root_bricks (``config.toml``).

Location, in order of precedence:

1. ``$ROOT_BRICKS_CONFIG`` — explicit file path (also used by tests).
2. Windows: ``%APPDATA%\\root-bricks\\config.toml``.
3. ``$XDG_CONFIG_HOME/root-bricks/config.toml``, falling back to
   ``~/.config/root-bricks/config.toml``.

Recognised keys: ``author``, ``license``, ``default_preset`` (strings) and
``brick_paths`` (list of directory strings, extra local brick sources).
``create`` uses ``author``/``license`` as defaults below answers files and
flags, and ``default_preset`` when no ``--preset``/``--brick`` is given.

Reading uses :mod:`tomllib` (``tomli`` on Python 3.10).  Writing is a small
hand-rolled serialiser for flat scalar / string-list values, so the CLI
needs no extra dependency just to save four keys.
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

if sys.version_info >= (3, 11):  # Python 3.11+
    import tomllib
else:  # Python 3.10
    import tomli as tomllib

KNOWN_KEYS: tuple[str, ...] = ("author", "license", "default_preset", "brick_paths")
_STRING_KEYS = frozenset({"author", "license", "default_preset"})


class ConfigError(ValueError):
    """Raised when the config file is unreadable or holds bad values."""

    exit_code = 3  # ValidationError's code in root_bricks.errors


def config_path(env: Mapping[str, str] | None = None) -> Path:
    """Return the config file path for the current platform/environment."""
    environ = os.environ if env is None else env
    override = environ.get("ROOT_BRICKS_CONFIG")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        appdata = environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
        return base / "root-bricks" / "config.toml"
    xdg = environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "root-bricks" / "config.toml"


def _validate(data: Mapping[str, Any], source: Path) -> dict[str, Any]:
    """Check the types of recognised keys; unknown keys pass through."""
    result: dict[str, Any] = {}
    for key, value in data.items():
        if key in _STRING_KEYS:
            if not isinstance(value, str):
                raise ConfigError(
                    f"Config {source}: '{key}' must be a string, "
                    f"got {type(value).__name__}."
                )
            result[key] = value
        elif key == "brick_paths":
            if isinstance(value, str):  # tolerate a single path as a string
                result[key] = [value]
            elif isinstance(value, list) and all(isinstance(v, str) for v in value):
                result[key] = list(value)
            else:
                raise ConfigError(
                    f"Config {source}: 'brick_paths' must be a list of strings."
                )
        else:
            result[key] = value
    return result


def load_config(path: Path | None = None) -> dict[str, Any]:
    """Load the user config; a missing file means an empty config."""
    target = path if path is not None else config_path()
    if not target.is_file():
        return {}
    try:
        with target.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ConfigError(f"Could not read config {target}: {exc}") from exc
    return _validate(data, target)


def _toml_value(value: Any) -> str:
    """Serialise one flat config value as TOML."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        # JSON string escaping is a subset of TOML basic-string escaping
        # for the characters that can appear in config values.
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (list, tuple)):
        items = ", ".join(_toml_value(item) for item in value)
        return f"[{items}]"
    raise ConfigError(
        f"Cannot write config value of type {type(value).__name__}: {value!r}. "
        "Only strings, numbers, booleans and lists of strings are supported."
    )


def save_config(data: Mapping[str, Any], path: Path | None = None) -> Path:
    """Write ``data`` as TOML to the config file, creating directories.

    Known keys are written first (in :data:`KNOWN_KEYS` order), then any
    other keys alphabetically.  The write is atomic via a temp file in the
    same directory.  Returns the path written.
    """
    target = path if path is not None else config_path()
    validated = _validate(data, target)
    ordered = [key for key in KNOWN_KEYS if key in validated]
    ordered += sorted(key for key in validated if key not in KNOWN_KEYS)
    lines = ["# root_bricks user configuration"]
    for key in ordered:
        if not key.replace("_", "").replace("-", "").isalnum():
            raise ConfigError(f"Invalid config key {key!r}.")
        lines.append(f"{key} = {_toml_value(validated[key])}")
    text = "\n".join(lines) + "\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    try:
        tmp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(tmp, target)
    finally:
        if tmp.exists():
            tmp.unlink()
    return target


def parse_config_value(key: str, raw: str) -> Any:
    """Parse a ``config set KEY VALUE`` string into a config value.

    ``brick_paths`` accepts an ``os.pathsep``- or comma-separated list;
    every other known key is a plain string.  Unknown keys raise
    :class:`ConfigError`.
    """
    if key not in KNOWN_KEYS:
        known = ", ".join(KNOWN_KEYS)
        raise ConfigError(f"Unknown config key {key!r}. Known keys: {known}.")
    if key == "brick_paths":
        parts: list[str] = []
        for chunk in raw.split(os.pathsep):
            parts.extend(piece.strip() for piece in chunk.split(","))
        return [part for part in parts if part]
    return raw


def format_config_value(value: Any) -> str:
    """Render a config value for human display (``config list``/``get``)."""
    if isinstance(value, (list, tuple)):
        return os.pathsep.join(str(item) for item in value)
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
