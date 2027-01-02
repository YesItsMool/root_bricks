"""Answers files: pre-supplied variable values in YAML, JSON, or TOML.

Two shapes are accepted::

    # flat: every key is a variable
    author: Mulchand
    backend_port: 9000

    # document: selection plus variables
    preset: mern
    bricks: [docker]
    variables:
      author: Mulchand

:func:`load_answers` returns just the variables mapping;
:func:`load_answers_document` returns the full parsed document.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]  # types-PyYAML not a dev dep

from ..errors import ValidationError

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - exercised only on Python 3.10
    import tomli as tomllib

__all__ = [
    "AnswersDocument",
    "load_answers",
    "load_answers_document",
    "write_answers",
]

_DOCUMENT_KEYS = {"name", "preset", "bricks", "variables"}


@dataclass(frozen=True)
class AnswersDocument:
    variables: dict[str, Any] = field(default_factory=dict)
    preset: str | None = None
    bricks: tuple[str, ...] = ()
    name: str | None = None


def load_answers(path: Path) -> dict[str, Any]:
    """Load an answers file and return its variables mapping."""
    return load_answers_document(path).variables


def load_answers_document(path: Path) -> AnswersDocument:
    path = Path(path)
    if not path.is_file():
        raise ValidationError(f"answers file not found: {path}")
    suffix = path.suffix.lower()
    try:
        if suffix in (".yaml", ".yml"):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        elif suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
        elif suffix == ".toml":
            with path.open("rb") as handle:
                data = tomllib.load(handle)
        else:
            raise ValidationError(
                f"unsupported answers file type {suffix!r} for {path}; "
                "use .yaml, .yml, .json, or .toml"
            )
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError(f"{path}: could not parse answers file: {exc}") from exc
    return parse_answers(data, source=str(path))


def parse_answers(data: Any, *, source: str = "answers") -> AnswersDocument:
    if data is None:
        return AnswersDocument()
    if not isinstance(data, dict):
        raise ValidationError(f"{source}: answers must be a mapping at the top level")
    if _DOCUMENT_KEYS & set(data) and isinstance(data.get("variables", {}), dict):
        variables = dict(data.get("variables") or {})
        # Flat keys alongside a document shape are treated as variables too,
        # unless they are the reserved document keys.
        for key, value in data.items():
            if key not in _DOCUMENT_KEYS:
                variables.setdefault(key, value)
        preset = data.get("preset")
        if preset is not None and not isinstance(preset, str):
            raise ValidationError(f"{source}: preset must be a string")
        bricks_raw = data.get("bricks") or []
        if not isinstance(bricks_raw, list) or not all(
            isinstance(b, str) for b in bricks_raw
        ):
            raise ValidationError(f"{source}: bricks must be a list of strings")
        name = data.get("name")
        if name is not None and not isinstance(name, str):
            raise ValidationError(f"{source}: name must be a string")
        return AnswersDocument(
            variables=_validate_variables(variables, source),
            preset=preset,
            bricks=tuple(bricks_raw),
            name=name,
        )
    return AnswersDocument(variables=_validate_variables(dict(data), source))


def _validate_variables(variables: dict[Any, Any], source: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in variables.items():
        if not isinstance(key, str) or not key.isidentifier():
            raise ValidationError(
                f"{source}: variable name {key!r} is not a valid identifier"
            )
        if value is not None and not isinstance(
            value, (str, int, float, bool, list, dict)
        ):
            raise ValidationError(
                f"{source}: variable {key!r} has unsupported value type "
                f"{type(value).__name__}"
            )
        result[key] = value
    return result


def write_answers(
    path: Path,
    variables: dict[str, Any],
    *,
    preset: str | None = None,
    bricks: tuple[str, ...] = (),
) -> Path:
    """Write an answers file (YAML/JSON/TOML by suffix) for later reuse."""
    path = Path(path)
    document: dict[str, Any] = {}
    if preset is not None:
        document["preset"] = preset
    if bricks:
        document["bricks"] = list(bricks)
    if document:
        document["variables"] = dict(variables)
        payload: dict[str, Any] = document
    else:
        payload = dict(variables)
    suffix = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if suffix in (".yaml", ".yml"):
        text = yaml.safe_dump(payload, sort_keys=True, allow_unicode=True)
    elif suffix == ".json":
        text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    elif suffix == ".toml":
        text = _dump_toml(payload)
    else:
        raise ValidationError(
            f"unsupported answers file type {suffix!r}; use .yaml, .json, or .toml"
        )
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def _dump_toml(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    tables: list[tuple[str, dict[str, Any]]] = []
    for key in sorted(payload):
        value = payload[key]
        if isinstance(value, dict):
            tables.append((key, value))
        else:
            lines.append(f"{key} = {_toml_value(value)}")
    for key, table in tables:
        lines.append("")
        lines.append(f"[{key}]")
        for sub_key in sorted(table):
            lines.append(f"{sub_key} = {_toml_value(table[sub_key])}")
    return "\n".join(lines) + "\n"


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_toml_value(item) for item in value) + "]"
    return json.dumps(str(value))
