"""Core data model: variables, bricks, presets, and project specs."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from ..errors import ValidationError

if TYPE_CHECKING:
    from collections.abc import Mapping

__all__ = [
    "Brick",
    "ConditionalFile",
    "Preset",
    "ProjectSpec",
    "Variable",
    "VariableType",
]

VariableType = Literal["str", "int", "float", "bool", "choice"]

_VARIABLE_TYPES: tuple[str, ...] = ("str", "int", "float", "bool", "choice")
_VARIABLE_KEYS = {
    "name",
    "type",
    "default",
    "required",
    "choices",
    "pattern",
    "minimum",
    "maximum",
    "prompt",
    "description",
    "secret",
}
_TRUE_WORDS = {"true", "1", "yes", "y", "on"}
_FALSE_WORDS = {"false", "0", "no", "n", "off"}


@dataclass(frozen=True)
class Variable:
    """A typed, validated template variable declared by a brick."""

    name: str
    type: VariableType = "str"
    default: Any = None
    required: bool = False
    choices: tuple[str, ...] = ()
    pattern: str | None = None
    minimum: float | None = None
    maximum: float | None = None
    prompt: str = ""
    description: str = ""
    secret: bool = False

    def __post_init__(self) -> None:
        problems: list[str] = []
        if not self.name or not self.name.isidentifier():
            problems.append(f"variable name {self.name!r} is not a valid identifier")
        if self.type not in _VARIABLE_TYPES:
            problems.append(
                f"variable {self.name!r}: type {self.type!r} is not one of "
                f"{', '.join(_VARIABLE_TYPES)}"
            )
        if self.type == "choice" and not self.choices:
            problems.append(f"variable {self.name!r}: choice type requires choices")
        if self.choices and self.type not in ("choice", "str"):
            problems.append(
                f"variable {self.name!r}: choices only apply to str/choice types"
            )
        if self.pattern is not None:
            try:
                re.compile(self.pattern)
            except re.error as exc:
                problems.append(f"variable {self.name!r}: invalid pattern: {exc}")
        if (
            self.minimum is not None
            and self.maximum is not None
            and self.minimum > self.maximum
        ):
            problems.append(
                f"variable {self.name!r}: minimum {self.minimum} > maximum {self.maximum}"
            )
        if problems:
            raise ValidationError(errors=problems)
        if self.default is not None:
            # Coerce/validate the declared default eagerly so a broken
            # brick.toml fails at load time, not mid-render.
            object.__setattr__(self, "default", self.validate(self.default))

    def validate(self, value: Any) -> Any:
        """Coerce ``value`` to this variable's type and validate it.

        Strings coming from ``--set`` flags / answers files are coerced
        (``"8000"`` -> ``8000``, ``"true"`` -> ``True``). Raises
        :class:`ValidationError` with a single descriptive error.
        """
        if value is None:
            if self.required:
                raise ValidationError(f"variable {self.name!r} is required")
            return None
        coerced = self._coerce(value)
        if self.choices and coerced not in self.choices:
            raise ValidationError(
                f"variable {self.name!r}: {coerced!r} is not one of "
                f"{', '.join(self.choices)}"
            )
        if (
            self.pattern is not None
            and isinstance(coerced, str)
            and re.fullmatch(self.pattern, coerced) is None
        ):
            raise ValidationError(
                f"variable {self.name!r}: {coerced!r} does not match "
                f"pattern {self.pattern!r}"
            )
        if isinstance(coerced, (int, float)) and not isinstance(coerced, bool):
            if self.minimum is not None and coerced < self.minimum:
                raise ValidationError(
                    f"variable {self.name!r}: {coerced} is below minimum {self.minimum:g}"
                )
            if self.maximum is not None and coerced > self.maximum:
                raise ValidationError(
                    f"variable {self.name!r}: {coerced} is above maximum {self.maximum:g}"
                )
        return coerced

    def _coerce(self, value: Any) -> Any:
        if self.type == "bool":
            if isinstance(value, bool):
                return value
            if isinstance(value, str) and value.strip().lower() in _TRUE_WORDS:
                return True
            if isinstance(value, str) and value.strip().lower() in _FALSE_WORDS:
                return False
            if isinstance(value, int) and value in (0, 1):
                return bool(value)
            raise ValidationError(
                f"variable {self.name!r}: {value!r} is not a boolean "
                "(use true/false)"
            )
        if self.type == "int":
            if isinstance(value, bool):
                raise ValidationError(f"variable {self.name!r}: {value!r} is not an int")
            if isinstance(value, int):
                return value
            if isinstance(value, float) and value.is_integer():
                return int(value)
            if isinstance(value, str):
                try:
                    return int(value.strip(), 10)
                except ValueError:
                    pass
            raise ValidationError(f"variable {self.name!r}: {value!r} is not an int")
        if self.type == "float":
            if isinstance(value, bool):
                raise ValidationError(
                    f"variable {self.name!r}: {value!r} is not a float"
                )
            if isinstance(value, (int, float)):
                return float(value)
            if isinstance(value, str):
                try:
                    return float(value.strip())
                except ValueError:
                    pass
            raise ValidationError(f"variable {self.name!r}: {value!r} is not a float")
        # str / choice
        if isinstance(value, str):
            return value
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return str(value)
        raise ValidationError(f"variable {self.name!r}: {value!r} is not a string")

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"name": self.name, "type": self.type}
        if self.default is not None:
            data["default"] = self.default
        if self.required:
            data["required"] = True
        if self.choices:
            data["choices"] = list(self.choices)
        if self.pattern is not None:
            data["pattern"] = self.pattern
        if self.minimum is not None:
            data["minimum"] = self.minimum
        if self.maximum is not None:
            data["maximum"] = self.maximum
        if self.prompt:
            data["prompt"] = self.prompt
        if self.description:
            data["description"] = self.description
        if self.secret:
            data["secret"] = True
        return data

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Variable:
        problems: list[str] = []
        unknown = sorted(set(data) - _VARIABLE_KEYS)
        if unknown:
            problems.append(
                f"variable {data.get('name', '?')!r}: unknown keys {', '.join(unknown)}"
            )
        name = data.get("name")
        if not isinstance(name, str) or not name:
            problems.append("variable entry is missing a string 'name'")
            raise ValidationError(errors=problems)
        var_type = data.get("type", "str")
        if var_type not in _VARIABLE_TYPES:
            problems.append(f"variable {name!r}: unknown type {var_type!r}")
            raise ValidationError(errors=problems)
        choices_raw = data.get("choices", ())
        if not isinstance(choices_raw, (list, tuple)) or not all(
            isinstance(c, str) for c in choices_raw
        ):
            problems.append(f"variable {name!r}: choices must be a list of strings")
            raise ValidationError(errors=problems)
        for key in ("minimum", "maximum"):
            bound = data.get(key)
            if bound is not None and (
                isinstance(bound, bool) or not isinstance(bound, (int, float))
            ):
                problems.append(f"variable {name!r}: {key} must be a number")
        for key in ("pattern", "prompt", "description"):
            if data.get(key) is not None and not isinstance(data.get(key), str):
                problems.append(f"variable {name!r}: {key} must be a string")
        for key in ("required", "secret"):
            if key in data and not isinstance(data[key], bool):
                problems.append(f"variable {name!r}: {key} must be a boolean")
        if problems:
            raise ValidationError(errors=problems)
        return cls(
            name=name,
            type=var_type,
            default=data.get("default"),
            required=bool(data.get("required", False)),
            choices=tuple(choices_raw),
            pattern=data.get("pattern"),
            minimum=data.get("minimum"),
            maximum=data.get("maximum"),
            prompt=str(data.get("prompt", "")),
            description=str(data.get("description", "")),
            secret=bool(data.get("secret", False)),
        )


@dataclass(frozen=True)
class ConditionalFile:
    """A file included only when ``when`` evaluates true.

    ``path`` is a glob matched against the output path (posix, relative to
    the target root).
    """

    path: str
    when: str


@dataclass(frozen=True)
class Brick:
    """One composable unit of a generated project."""

    name: str
    version: str
    category: str
    description: str
    path: Path
    requires: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    provides: tuple[str, ...] = ()
    exclusive: tuple[str, ...] = ()
    variables: tuple[Variable, ...] = ()
    conditionals: tuple[ConditionalFile, ...] = ()
    hooks: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    tags: tuple[str, ...] = ()
    source: str = "builtin"

    @property
    def files_dir(self) -> Path:
        return self.path / "files"

    def variable(self, name: str) -> Variable | None:
        for var in self.variables:
            if var.name == name:
                return var
        return None

    def to_dict(self) -> dict[str, Any]:
        """JSON-safe summary. The filesystem path is deliberately omitted."""
        return {
            "name": self.name,
            "version": self.version,
            "category": self.category,
            "description": self.description,
            "source": self.source,
            "requires": list(self.requires),
            "conflicts": list(self.conflicts),
            "provides": list(self.provides),
            "exclusive": list(self.exclusive),
            "tags": list(self.tags),
            "variables": [var.to_dict() for var in self.variables],
            "conditionals": [
                {"path": cond.path, "when": cond.when} for cond in self.conditionals
            ],
            "hooks": {event: list(cmds) for event, cmds in self.hooks.items()},
        }


@dataclass(frozen=True)
class Preset:
    """A named bundle of bricks plus wiring variables."""

    name: str
    description: str
    bricks: tuple[str, ...]
    variables: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "bricks": list(self.bricks),
            "variables": dict(self.variables),
        }


@dataclass
class ProjectSpec:
    """What the user asked for: a name, bricks and/or a preset, variables.

    Variable layers, lowest to highest precedence: brick defaults <
    ``defaults`` (e.g. user config author/license) < preset variables <
    ``answers`` (answers file) < ``variables`` (``--set`` flags and
    interactive answers, already merged by the caller).
    """

    name: str
    bricks: tuple[str, ...] = ()
    preset: str | None = None
    variables: dict[str, Any] = field(default_factory=dict)
    target_dir: Path | None = None
    answers: dict[str, Any] = field(default_factory=dict)
    defaults: dict[str, Any] = field(default_factory=dict)

    @property
    def target(self) -> Path:
        """Resolved output directory (``target_dir`` or ``cwd / name``)."""
        if self.target_dir is not None:
            return Path(self.target_dir).expanduser()
        return Path.cwd() / self.name
