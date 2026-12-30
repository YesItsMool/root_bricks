"""Load and validate a brick directory (``brick.toml`` + ``files/``)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from ..core.model import Brick, ConditionalFile, Variable
from ..errors import ValidationError

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover - exercised only on Python 3.10
    import tomli as tomllib

__all__ = ["load_brick", "parse_brick_toml"]

_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_TOP_LEVEL_KEYS = {"brick", "variables", "conditional", "hooks"}
_BRICK_KEYS = {
    "name",
    "version",
    "category",
    "description",
    "requires",
    "conflicts",
    "provides",
    "exclusive",
    "tags",
}
_LIST_KEYS = ("requires", "conflicts", "provides", "exclusive", "tags")
_SUPPORTED_HOOKS = {"post_apply"}


def load_brick(path: Path, source: str = "local") -> Brick:
    """Parse ``path/brick.toml`` into a :class:`Brick`.

    ``path`` is the brick root directory. Raises :class:`ValidationError`
    listing every schema problem found.
    """
    path = Path(path)
    toml_path = path / "brick.toml"
    if not toml_path.is_file():
        raise ValidationError(f"no brick.toml found in {path}")
    try:
        with toml_path.open("rb") as handle:
            data: dict[str, Any] = tomllib.load(handle)
    except tomllib.TOMLDecodeError as exc:
        raise ValidationError(f"{toml_path}: invalid TOML: {exc}") from exc
    except OSError as exc:
        raise ValidationError(f"{toml_path}: cannot read: {exc}") from exc
    return parse_brick_toml(data, path=path, source=source)


def parse_brick_toml(data: dict[str, Any], *, path: Path, source: str) -> Brick:
    """Validate already-parsed brick.toml ``data`` and build a Brick."""
    problems: list[str] = []
    unknown_top = sorted(set(data) - _TOP_LEVEL_KEYS)
    if unknown_top:
        problems.append(f"unknown top-level keys: {', '.join(unknown_top)}")

    meta = data.get("brick")
    if not isinstance(meta, dict):
        raise ValidationError(
            errors=[*problems, "brick.toml is missing the [brick] table"]
        )
    unknown_meta = sorted(set(meta) - _BRICK_KEYS)
    if unknown_meta:
        problems.append(f"[brick] unknown keys: {', '.join(unknown_meta)}")

    name = meta.get("name")
    if not isinstance(name, str) or not _NAME_RE.match(name):
        problems.append(
            f"[brick] name {name!r} must match {_NAME_RE.pattern} "
            "(lowercase letters, digits, hyphens)"
        )
        name = name if isinstance(name, str) else ""
    version = meta.get("version")
    if not isinstance(version, str) or not version.strip():
        problems.append("[brick] version must be a non-empty string")
        version = ""
    category = meta.get("category")
    if not isinstance(category, str) or not category.strip():
        problems.append("[brick] category must be a non-empty string")
        category = ""
    description = meta.get("description")
    if not isinstance(description, str) or not description.strip():
        problems.append("[brick] description must be a non-empty string")
        description = ""

    lists: dict[str, tuple[str, ...]] = {}
    for key in _LIST_KEYS:
        value = meta.get(key, [])
        if not isinstance(value, list) or not all(
            isinstance(item, str) and item for item in value
        ):
            problems.append(f"[brick] {key} must be a list of non-empty strings")
            value = []
        if len(set(value)) != len(value):
            problems.append(f"[brick] {key} contains duplicates")
        lists[key] = tuple(value)
    for dep in lists["requires"] + lists["conflicts"]:
        if not _NAME_RE.match(dep):
            problems.append(f"[brick] referenced brick name {dep!r} is invalid")
    if name and name in lists["requires"]:
        problems.append(f"[brick] {name!r} cannot require itself")
    if name and name in lists["conflicts"]:
        problems.append(f"[brick] {name!r} cannot conflict with itself")

    variables = _parse_variables(data.get("variables", []), problems)
    conditionals = _parse_conditionals(data.get("conditional", []), problems)
    hooks = _parse_hooks(data.get("hooks", {}), problems)

    if problems:
        where = f"{path / 'brick.toml'}: " if path else ""
        raise ValidationError(errors=[f"{where}{problem}" for problem in problems])

    return Brick(
        name=name,
        version=version,
        category=category.strip().lower(),
        description=description.strip(),
        path=Path(path),
        requires=lists["requires"],
        conflicts=lists["conflicts"],
        provides=lists["provides"],
        exclusive=lists["exclusive"],
        variables=variables,
        conditionals=conditionals,
        hooks=hooks,
        tags=lists["tags"],
        source=source,
    )


def _parse_variables(raw: Any, problems: list[str]) -> tuple[Variable, ...]:
    if not isinstance(raw, list):
        problems.append("[[variables]] must be a list of tables")
        return ()
    variables: list[Variable] = []
    seen: set[str] = set()
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict):
            problems.append(f"variables[{index}] must be a table")
            continue
        try:
            variable = Variable.from_dict(entry)
        except ValidationError as exc:
            problems.extend(exc.errors or [str(exc)])
            continue
        if variable.name in seen:
            problems.append(f"duplicate variable {variable.name!r}")
            continue
        seen.add(variable.name)
        variables.append(variable)
    return tuple(variables)


def _parse_conditionals(
    raw: Any, problems: list[str]
) -> tuple[ConditionalFile, ...]:
    if not isinstance(raw, list):
        problems.append("[[conditional]] must be a list of tables")
        return ()
    conditionals: list[ConditionalFile] = []
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict):
            problems.append(f"conditional[{index}] must be a table")
            continue
        unknown = sorted(set(entry) - {"path", "when"})
        if unknown:
            problems.append(
                f"conditional[{index}] unknown keys: {', '.join(unknown)}"
            )
        cond_path = entry.get("path")
        when = entry.get("when")
        if not isinstance(cond_path, str) or not cond_path:
            problems.append(f"conditional[{index}] path must be a non-empty string")
            continue
        if cond_path.startswith("/") or ".." in Path(cond_path).parts:
            problems.append(
                f"conditional[{index}] path {cond_path!r} must be relative "
                "and stay inside the project"
            )
            continue
        if not isinstance(when, str) or not when.strip():
            problems.append(f"conditional[{index}] when must be a non-empty string")
            continue
        conditionals.append(ConditionalFile(path=cond_path, when=when))
    return tuple(conditionals)


def _parse_hooks(raw: Any, problems: list[str]) -> dict[str, tuple[str, ...]]:
    if not isinstance(raw, dict):
        problems.append("[hooks] must be a table of event -> list of commands")
        return {}
    hooks: dict[str, tuple[str, ...]] = {}
    for event, commands in raw.items():
        if event not in _SUPPORTED_HOOKS:
            problems.append(
                f"[hooks] unsupported event {event!r}; "
                f"supported: {', '.join(sorted(_SUPPORTED_HOOKS))}"
            )
            continue
        if not isinstance(commands, list) or not all(
            isinstance(cmd, str) and cmd.strip() for cmd in commands
        ):
            problems.append(
                f"[hooks] {event} must be a list of non-empty command strings"
            )
            continue
        hooks[event] = tuple(commands)
    return hooks
