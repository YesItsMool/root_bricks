"""Variable merging, validation, and derived-variable computation.

Merge order (lowest to highest precedence): brick defaults < config
defaults < preset variables < answers file < user variables (``--set``
flags / interactive answers). Same-name variables declared by several
bricks must agree on type; conflicting defaults keep the first brick's
value in resolved order and record a note.

Derived variables computed after merging: ``project_slug``,
``package_name``, ``api_base_url`` (when ``backend_port`` is present) and
``cors_origins`` (when ``frontend_port`` or ``backend_port`` is present).
``api_base_url`` / ``cors_origins`` / ``project_slug`` / ``package_name``
may be overridden explicitly by the user. String defaults may reference
``{project_slug}``, ``{package_name}`` or ``{project_name}`` placeholders
(e.g. a default ``database_url``), which are interpolated after the
derived values are known.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from .. import __version__ as _root_bricks_version
from ..errors import ValidationError
from ..render.filters import slugify, snake_case

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from .model import Brick, Preset, ProjectSpec, Variable

__all__ = [
    "DERIVED_VARIABLES",
    "INTERNAL_CONTEXT_KEYS",
    "ResolvedVariables",
    "build_context",
    "collect_definitions",
    "resolve_variables",
]

DERIVED_VARIABLES = ("project_slug", "package_name", "api_base_url", "cors_origins")

#: Context keys injected for templates; excluded from the manifest.
INTERNAL_CONTEXT_KEYS = frozenset(
    {
        "bricks",
        "capabilities",
        "brick_categories",
        "selected_bricks",
        "preset",
        "root_bricks_version",
    }
)

_GLOBAL_FALLBACKS: dict[str, Any] = {
    "description": "",
    "author": "",
    "license": "MIT",
}
_PLACEHOLDER_RE = re.compile(r"\{(project_slug|package_name|project_name)\}")


@dataclass(frozen=True)
class ResolvedVariables:
    context: dict[str, Any]
    definitions: dict[str, Variable]
    notes: tuple[str, ...] = ()
    secret_names: frozenset[str] = field(default_factory=frozenset)


def collect_definitions(
    bricks: Sequence[Brick],
) -> tuple[dict[str, Variable], tuple[str, ...]]:
    """Merge variable declarations from ``bricks`` (resolved order).

    First definition wins. A later definition with a different type is a
    :class:`ValidationError`; a different default (or different choices)
    keeps the first and records a note.
    """
    definitions: dict[str, Variable] = {}
    owners: dict[str, str] = {}
    notes: list[str] = []
    problems: list[str] = []
    for brick in bricks:
        for variable in brick.variables:
            existing = definitions.get(variable.name)
            if existing is None:
                definitions[variable.name] = variable
                owners[variable.name] = brick.name
                continue
            if existing.type != variable.type:
                problems.append(
                    f"variable {variable.name!r} declared with conflicting types: "
                    f"{existing.type!r} by brick {owners[variable.name]!r}, "
                    f"{variable.type!r} by brick {brick.name!r}"
                )
                continue
            if (
                existing.default is not None
                and variable.default is not None
                and existing.default != variable.default
            ):
                notes.append(
                    f"variable {variable.name!r}: brick {brick.name!r} default "
                    f"{variable.default!r} ignored; using {existing.default!r} "
                    f"from brick {owners[variable.name]!r} (first definition wins)"
                )
            if existing.secret != variable.secret and variable.secret:
                notes.append(
                    f"variable {variable.name!r}: marked secret by brick "
                    f"{brick.name!r}; treating it as secret"
                )
                # Upgrade secrecy without changing the winning definition.
                definitions[variable.name] = replace(existing, secret=True)
    if problems:
        raise ValidationError(errors=problems)
    return definitions, tuple(notes)


def resolve_variables(
    bricks: Sequence[Brick],
    *,
    project_name: str,
    preset: Preset | None = None,
    config_defaults: Mapping[str, Any] | None = None,
    answers: Mapping[str, Any] | None = None,
    user_variables: Mapping[str, Any] | None = None,
) -> ResolvedVariables:
    """Build the final render context for a resolved brick set."""
    definitions, notes = collect_definitions(bricks)
    note_list = list(notes)
    values: dict[str, Any] = {}
    # Track which values came from brick/preset defaults so placeholder
    # interpolation does not rewrite explicit user input.
    interpolatable: set[str] = set()

    for name, variable in definitions.items():
        if variable.default is not None:
            values[name] = variable.default
            interpolatable.add(name)

    layers: list[tuple[str, Mapping[str, Any], bool]] = [
        ("config defaults", config_defaults or {}, False),
        ("preset variables", preset.variables if preset else {}, True),
        ("answers file", answers or {}, False),
        ("user variables", user_variables or {}, False),
    ]
    errors: list[str] = []
    for _layer_name, layer, may_interpolate in layers:
        for name, raw in layer.items():
            if raw is None:
                continue
            definition = definitions.get(name)
            if definition is not None:
                try:
                    values[name] = definition.validate(raw)
                except ValidationError as exc:
                    errors.extend(exc.errors or [str(exc)])
                    continue
            else:
                # Unknown names pass through: --set may define ad-hoc
                # template variables, and derived names may be overridden.
                values[name] = raw
            if may_interpolate:
                interpolatable.add(name)
            else:
                interpolatable.discard(name)

    if "project_name" not in values:
        values["project_name"] = project_name
    for name, fallback in _GLOBAL_FALLBACKS.items():
        values.setdefault(name, fallback)

    for name, variable in definitions.items():
        if variable.required and values.get(name) is None:
            errors.append(
                f"variable {name!r} is required"
                + (f" ({variable.prompt})" if variable.prompt else "")
                + " but no value was supplied"
            )
    if errors:
        raise ValidationError(errors=errors)

    _derive(values, user_variables or {}, answers or {})
    _interpolate(values, interpolatable)

    context = dict(values)
    context["bricks"] = frozenset(brick.name for brick in bricks)
    context["capabilities"] = frozenset(
        cap for brick in bricks for cap in brick.provides
    )
    context["selected_bricks"] = tuple(brick.name for brick in bricks)
    context["brick_categories"] = tuple(
        sorted({brick.category for brick in bricks})
    )
    context["preset"] = preset.name if preset else None
    context["root_bricks_version"] = _root_bricks_version

    secret_names = frozenset(
        name for name, var in definitions.items() if var.secret
    )
    return ResolvedVariables(
        context=context,
        definitions=definitions,
        notes=tuple(note_list),
        secret_names=secret_names,
    )


def build_context(
    spec: ProjectSpec,
    bricks: Sequence[Brick],
    preset: Preset | None = None,
) -> ResolvedVariables:
    """Convenience wrapper taking the layers from a :class:`ProjectSpec`."""
    return resolve_variables(
        bricks,
        project_name=spec.name,
        preset=preset,
        config_defaults=spec.defaults,
        answers=spec.answers,
        user_variables=spec.variables,
    )


def _derive(
    values: dict[str, Any],
    user_variables: Mapping[str, Any],
    answers: Mapping[str, Any],
) -> None:
    explicit = {**answers, **user_variables}
    project_name = str(values.get("project_name") or "")
    slug = slugify(project_name) or "project"
    if "project_slug" not in explicit:
        values["project_slug"] = slug
    if "package_name" not in explicit:
        package = snake_case(str(values.get("project_slug") or slug))
        if not package:
            package = "project"
        if package[0].isdigit():
            package = f"app_{package}"
        values["package_name"] = package
    if "api_base_url" not in explicit and "backend_port" in values:
        backend_port = values["backend_port"]
        values["api_base_url"] = f"http://localhost:{backend_port}"
    if "cors_origins" not in explicit and (
        "frontend_port" in values or "backend_port" in values
    ):
        frontend_port = values.get("frontend_port", 5173)
        values["cors_origins"] = f"http://localhost:{frontend_port}"


def _interpolate(values: dict[str, Any], interpolatable: set[str]) -> None:
    replacements = {
        "project_slug": str(values.get("project_slug", "")),
        "package_name": str(values.get("package_name", "")),
        "project_name": str(values.get("project_name", "")),
    }
    for name in interpolatable:
        value = values.get(name)
        if isinstance(value, str) and "{" in value:
            values[name] = _PLACEHOLDER_RE.sub(
                lambda match: replacements[match.group(1)], value
            )
