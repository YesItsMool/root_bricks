"""Zero-dependency JSON Schema / contract exporter for ``root-bricks schema``.

Introspects the live argparse parser, core constants, and brick registry so
AI coding agents, MCP servers, and future GUIs can discover commands, flags,
exit codes, file formats, and brick variable forms without scraping stdout.
"""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, Any

from .. import __version__
from ..core.manifest import SCHEMA_VERSION as MANIFEST_SCHEMA_VERSION
from ..core.model import _VARIABLE_KEYS, _VARIABLE_TYPES
from ..registry.loader import _BRICK_KEYS, _NAME_RE, _SUPPORTED_HOOKS, _TOP_LEVEL_KEYS
from .config import KNOWN_KEYS as CONFIG_KNOWN_KEYS

if TYPE_CHECKING:
    from ..core.model import Brick, Variable
    from ..registry.registry import Registry

__all__ = ["SCHEMA_TARGETS", "build_schema"]

SCHEMA_TARGETS: tuple[str, ...] = (
    "all",
    "cli",
    "manifest",
    "lockfile",
    "brick",
    "answers",
    "config",
    "catalog",
)

_DRAFT = "https://json-schema.org/draft/2020-12/schema"


def _exit_codes() -> dict[str, str]:
    return {
        "0": "ok",
        "1": "runtime_or_not_found_error",
        "2": "usage_error",
        "3": "validation_error",
        "4": "conflict_error",
        "130": "cancelled",
    }


def _describe_parser(parser: argparse.ArgumentParser) -> list[dict[str, Any]]:
    commands: list[dict[str, Any]] = []
    sub_action = next(
        (a for a in parser._actions if isinstance(a, argparse._SubParsersAction)),
        None,
    )
    if sub_action is None:
        return commands
    seen: set[int] = set()
    aliases_by_id: dict[int, list[str]] = {}
    for name, subparser in sub_action.choices.items():
        aliases_by_id.setdefault(id(subparser), []).append(name)
    for name, subparser in sub_action.choices.items():
        pid = id(subparser)
        if pid in seen:
            continue
        seen.add(pid)
        all_names = aliases_by_id[pid]
        options: list[dict[str, Any]] = []
        positionals: list[dict[str, Any]] = []
        for action in subparser._actions:
            if isinstance(action, argparse._HelpAction):
                continue
            entry: dict[str, Any] = {
                "dest": action.dest,
                "help": action.help or "",
                "required": bool(getattr(action, "required", False)),
            }
            if action.choices is not None:
                entry["choices"] = [str(c) for c in action.choices]
            if action.nargs is not None:
                entry["nargs"] = str(action.nargs)
            if action.option_strings:
                entry["flags"] = list(action.option_strings)
                options.append(entry)
            else:
                positionals.append(entry)
        commands.append(
            {
                "name": name,
                "aliases": [a for a in all_names if a != name],
                "positionals": positionals,
                "options": options,
            }
        )
    return commands


def _cli_contract(parser: argparse.ArgumentParser) -> dict[str, Any]:
    return {
        "name": "root-bricks",
        "version": __version__,
        "output_contract": {
            "json_flag": "--json",
            "json_stdout": True,
            "json_errors_stdout": True,
            "human_errors_stderr": True,
        },
        "exit_codes": _exit_codes(),
        "commands": _describe_parser(parser),
    }


def _manifest_schema() -> dict[str, Any]:
    return {
        "$schema": _DRAFT,
        "title": "root_bricks manifest.json",
        "type": "object",
        "required": ["schema_version", "project_name", "bricks", "root_bricks_version"],
        "properties": {
            "schema_version": {"type": "integer", "const": MANIFEST_SCHEMA_VERSION},
            "project_name": {"type": "string", "minLength": 1},
            "preset": {"type": ["string", "null"]},
            "root_bricks_version": {"type": "string"},
            "created_at": {"type": "string"},
            "updated_at": {"type": "string"},
            "bricks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name"],
                    "properties": {
                        "name": {"type": "string", "pattern": _NAME_RE.pattern},
                        "version": {"type": "string"},
                        "category": {"type": "string"},
                        "source": {"type": "string"},
                    },
                },
            },
            "variables": {"type": "object", "additionalProperties": True},
        },
    }


def _lockfile_schema() -> dict[str, Any]:
    return {
        "$schema": _DRAFT,
        "title": "root_bricks lock.json",
        "type": "object",
        "required": ["schema_version", "root_bricks_version", "bricks", "files"],
        "properties": {
            "schema_version": {"type": "integer", "const": MANIFEST_SCHEMA_VERSION},
            "root_bricks_version": {"type": "string"},
            "bricks": {
                "type": "array",
                "items": {"type": "string"},
            },
            "files": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["path", "sha256", "brick", "mode"],
                    "properties": {
                        "path": {"type": "string"},
                        "sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                        "brick": {"type": "string"},
                        "mode": {"type": "string"},
                    },
                },
            },
        },
    }


def _brick_schema() -> dict[str, Any]:
    return {
        "$schema": _DRAFT,
        "title": "root_bricks brick.toml",
        "type": "object",
        "required": ["brick"],
        "additionalProperties": False,
        "properties": {
            "brick": {
                "type": "object",
                "required": ["name", "version", "category", "description"],
                "additionalProperties": False,
                "properties": {
                    "name": {"type": "string", "pattern": _NAME_RE.pattern},
                    "version": {"type": "string"},
                    "category": {"type": "string"},
                    "description": {"type": "string"},
                    "requires": {"type": "array", "items": {"type": "string"}},
                    "conflicts": {"type": "array", "items": {"type": "string"}},
                    "provides": {"type": "array", "items": {"type": "string"}},
                    "exclusive": {"type": "array", "items": {"type": "string"}},
                    "tags": {"type": "array", "items": {"type": "string"}},
                },
                "x-allowed-keys": sorted(_BRICK_KEYS),
            },
            "variables": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "type"],
                    "additionalProperties": False,
                    "properties": {
                        "name": {"type": "string"},
                        "type": {"type": "string", "enum": list(_VARIABLE_TYPES)},
                        "default": {},
                        "required": {"type": "boolean"},
                        "choices": {"type": "array"},
                        "pattern": {"type": "string"},
                        "minimum": {"type": "number"},
                        "maximum": {"type": "number"},
                        "prompt": {"type": "string"},
                        "description": {"type": "string"},
                        "secret": {"type": "boolean"},
                    },
                    "x-allowed-keys": sorted(_VARIABLE_KEYS),
                },
            },
            "conditional": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["path", "when"],
                    "additionalProperties": False,
                    "properties": {
                        "path": {"type": "string"},
                        "when": {"type": "string"},
                    },
                },
            },
            "hooks": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    hook: {"type": "array", "items": {"type": "string"}}
                    for hook in sorted(_SUPPORTED_HOOKS)
                },
            },
        },
        "x-top-level-keys": sorted(_TOP_LEVEL_KEYS),
    }


def _answers_schema() -> dict[str, Any]:
    return {
        "$schema": _DRAFT,
        "title": "root_bricks answers file (.yaml/.json/.toml)",
        "type": "object",
        "properties": {
            "preset": {"type": "string"},
            "bricks": {"type": "array", "items": {"type": "string"}},
            "variables": {"type": "object", "additionalProperties": True},
        },
        "additionalProperties": True,
    }


def _config_schema() -> dict[str, Any]:
    return {
        "$schema": _DRAFT,
        "title": "root_bricks user config.toml",
        "type": "object",
        "properties": {
            "author": {"type": "string"},
            "license": {"type": "string"},
            "default_preset": {"type": "string"},
            "brick_paths": {
                "oneOf": [
                    {"type": "array", "items": {"type": "string"}},
                    {"type": "string"},
                ]
            },
        },
        "additionalProperties": True,
        "x-known-keys": list(CONFIG_KNOWN_KEYS),
    }


def _variable_to_json_schema(var: Variable) -> dict[str, Any]:
    type_map = {
        "str": "string",
        "int": "integer",
        "float": "number",
        "bool": "boolean",
        "choice": "string",
    }
    prop: dict[str, Any] = {"type": type_map.get(var.type, "string")}
    if var.description:
        prop["description"] = var.description
    if var.prompt:
        prop["title"] = var.prompt
    if var.default is not None:
        prop["default"] = "***" if var.secret else var.default
    if var.choices:
        prop["enum"] = list(var.choices)
    if var.pattern:
        prop["pattern"] = var.pattern
    if var.minimum is not None:
        prop["minimum"] = var.minimum
    if var.maximum is not None:
        prop["maximum"] = var.maximum
    if var.secret:
        prop["x-secret"] = True
    return prop


def _brick_catalog_entry(brick: Brick) -> dict[str, Any]:
    properties: dict[str, Any] = {}
    required: list[str] = []
    for var in brick.variables:
        properties[var.name] = _variable_to_json_schema(var)
        if var.required:
            required.append(var.name)
    data = brick.to_dict()
    data.pop("path", None)  # keep output portable across OSes
    data["variables_schema"] = {
        "type": "object",
        "properties": properties,
        "required": required,
    }
    return data


def _catalog_payload(registry: Registry | None) -> dict[str, Any]:
    if registry is None:
        return {"registry_available": False, "bricks": [], "presets": []}
    return {
        "registry_available": True,
        "bricks": [_brick_catalog_entry(b) for b in registry.all()],
        "presets": [p.to_dict() for p in registry.presets()],
    }


def build_schema(
    target: str,
    *,
    parser: argparse.ArgumentParser,
    registry: Registry | None = None,
) -> dict[str, Any]:
    """Build the requested schema or contract bundle."""
    from collections.abc import Callable

    builders: dict[str, Callable[[], dict[str, Any]]] = {
        "cli": lambda: _cli_contract(parser),
        "manifest": _manifest_schema,
        "lockfile": _lockfile_schema,
        "brick": _brick_schema,
        "answers": _answers_schema,
        "config": _config_schema,
        "catalog": lambda: _catalog_payload(registry),
    }
    if target == "all":
        return {
            "schema_version": 1,
            "root_bricks_version": __version__,
            "cli": _cli_contract(parser),
            "schemas": {
                "manifest": _manifest_schema(),
                "lockfile": _lockfile_schema(),
                "brick": _brick_schema(),
                "answers": _answers_schema(),
                "config": _config_schema(),
            },
        }
    if target not in builders:
        choices = ", ".join(SCHEMA_TARGETS)
        raise ValueError(f"unknown schema target {target!r}; choose from: {choices}")
    return builders[target]()
