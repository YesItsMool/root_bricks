"""root_bricks v3 command-line interface.

Composable bricks are the v3 way::

    root-bricks create my-app --preset fastapi-react-postgres
    root-bricks create my-api --brick fastapi --brick postgres --set backend_port=9000
    root-bricks plan my-app --preset mern
    root-bricks diff my-app --preset mern
    root-bricks list [--category backend] [--search api]
    root-bricks info fastapi
    root-bricks validate [path]
    root-bricks doctor [--project DIR]
    root-bricks config [list|get KEY|set KEY VALUE]
    root-bricks version

The v2 template form keeps working: ``root-bricks create <template> <name>``
(two positionals) and its ``init``/``new`` aliases scaffold through the
legacy engine.  Every command accepts ``--json`` for a single JSON object
on stdout; human errors go to stderr.  Exit codes follow
:mod:`root_bricks.errors`: 0 ok, 1 failure, 2 usage, 3 validation,
4 brick conflict, 130 cancelled.

The v3 engine (``root_bricks.api`` / ``registry`` / ``core``) is imported
lazily inside the commands that need it, so ``--help``, ``--version``,
``config``, ``doctor`` and the legacy template commands work even in a
partial build.
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import importlib
import inspect
import json
import os
import re
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, is_dataclass
from pathlib import Path
from typing import Any

from root_bricks import __version__
from root_bricks.core.variables import DERIVED_VARIABLES as _CORE_DERIVED_VARIABLES
from root_bricks.scaffold import create_project as _legacy_create_project
from root_bricks.scaffold import list_templates as _legacy_list_templates
from root_bricks.scaffold import load_config as _legacy_load_config
from root_bricks.scaffold import validate_project as _legacy_validate_project

from .config import KNOWN_KEYS, format_config_value, load_config, parse_config_value
from .config import config_path as _config_path
from .config import save_config as _save_config
from .doctor import project_checks, run_doctor
from .output import emit, emit_error
from .prompts import prompt_choice, prompt_confirm, prompt_for_variables, prompt_text

HELP = """root-bricks — compose complete projects from bricks, frontend + backend linked.

Usage:
  root-bricks create <name> --preset <preset>     Create a project (v3 bricks)
  root-bricks create <name> --brick <brick> ...   Create from chosen bricks
  root-bricks create <template> <name>            Create from a legacy template
  root-bricks create                              Interactive create wizard
  root-bricks add <brick...> [-C DIR]             Add bricks to an existing project
  root-bricks list [--category C] [--search Q]    Bricks, presets, legacy templates
  root-bricks info <name>                         Brick / preset / template details
  root-bricks plan <name> --preset <preset>       Show what create would write
  root-bricks diff <name> --preset <preset>       Unified diff vs existing files
  root-bricks explain [name] [--all] [--format F] Dependency graph & wiring summary
  root-bricks schema [target] [--out FILE]        JSON Schema / CLI contract export
  root-bricks validate [path] [--allow-modified]  Validate bricks or a project
  root-bricks doctor [--project DIR]              Check the local toolchain
  root-bricks config [list|get|set]               User config (author, license, ...)
  root-bricks version                             Print the version
  root-bricks run --project_name ...              Legacy full-stack generator
  root-bricks interactive                         Legacy interactive wizard
  root-bricks --version

Every command accepts --json for machine-readable output.
Create options: --answers FILE, --set key=value, -o/--output DIR (parent
directory), --dry-run, --force, --yes, --interactive, --allow-hooks,
--no-hooks, --allow-plugins.

Examples:
  root-bricks create my-shop --preset mern
  root-bricks create my-api --brick fastapi --brick postgres --set backend_port=9000
  root-bricks add mlops --project ./my-api --dry-run
  root-bricks explain --preset ai-rag-fullstack --format mermaid
  root-bricks schema all --out schema.json
  root-bricks create fastapi my-api --author "Mulchand" --license MIT
  root-bricks plan my-app --preset fastapi-api --json
"""

_DERIVED_VARIABLES = frozenset({"project_name", *_CORE_DERIVED_VARIABLES})


class CliError(Exception):
    """A CLI-level failure carrying its process exit code."""

    exit_code = 1

    def __init__(self, message: str, exit_code: int | None = None) -> None:
        super().__init__(message)
        if exit_code is not None:
            self.exit_code = exit_code


class UsageCliError(CliError):
    """Invalid argument combination (exit code 2, like argparse)."""

    exit_code = 2


class _Parser(argparse.ArgumentParser):
    """ArgumentParser whose errors honour --json and exit with code 2."""

    json_mode = False

    def error(self, message: str) -> Any:
        emit_error(message, 2, self.json_mode or "--json" in sys.argv[1:])
        raise SystemExit(2)


def _json_mode(args: argparse.Namespace) -> bool:
    return bool(getattr(args, "json", False))


def _is_tty() -> bool:
    try:
        return bool(sys.stdin.isatty())
    except (AttributeError, ValueError):
        return False


def _jsonable(value: Any) -> Any:
    """Recursively convert engine objects into JSON-safe values."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (set, frozenset)):
        return [_jsonable(item) for item in sorted(value, key=str)]
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        return _jsonable(to_dict())
    if is_dataclass(value) and not isinstance(value, type):
        return {
            name: _jsonable(getattr(value, name))
            for name in value.__dataclass_fields__
            if not name.startswith("_")
        }
    return str(value)


def _object_dict(obj: Any, fields: Sequence[str]) -> dict[str, Any]:
    to_dict = getattr(obj, "to_dict", None)
    if callable(to_dict):
        data = _jsonable(to_dict())
        if isinstance(data, dict):
            return data
    return {name: _jsonable(getattr(obj, name)) for name in fields if hasattr(obj, name)}


def _brick_dict(brick: Any) -> dict[str, Any]:
    data = _object_dict(
        brick,
        (
            "name", "version", "category", "description", "source", "requires",
            "conflicts", "provides", "exclusive", "tags", "variables",
        ),
    )
    data.setdefault("kind", "brick")
    return data


def _preset_dict(preset: Any) -> dict[str, Any]:
    data = _object_dict(preset, ("name", "description", "bricks", "variables"))
    data.setdefault("kind", "preset")
    return data


def _legacy_dict(template: Any) -> dict[str, Any]:
    return {
        "name": template.name,
        "description": template.description,
        "kind": "legacy-template",
        "files": len(getattr(template, "files", {}) or {}),
        "notes": list(getattr(template, "notes", ()) or ()),
    }


def _call_with_supported_kwargs(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """Call ``func`` passing only the keyword arguments it accepts."""
    try:
        parameters = inspect.signature(func).parameters
    except (TypeError, ValueError):
        return func(*args, **kwargs)
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in parameters.values()):
        return func(*args, **kwargs)
    supported = {key: value for key, value in kwargs.items() if key in parameters}
    return func(*args, **supported)


# --------------------------------------------------------------------------
# Lazy engine access (api / registry may not exist in a partial build)
# --------------------------------------------------------------------------


def _get_api() -> Any | None:
    """Return the ``root_bricks.api`` module, or None if unavailable."""
    try:
        return importlib.import_module("root_bricks.api")
    except ImportError:
        return None


def _load_registry(
    config: Mapping[str, Any],
    *,
    strict: bool = False,
    include_entry_points: bool = False,
) -> tuple[Any | None, str | None]:
    """Build the brick registry, honouring config ``brick_paths``.

    Returns ``(registry, None)`` or ``(None, reason)`` when the registry
    package is missing.  With ``strict``, a registry that exists but fails
    to load (e.g. an invalid local brick) raises instead of degrading.
    Entry-point plugins are only loaded when ``include_entry_points=True``.
    """
    try:
        registry_module = importlib.import_module("root_bricks.registry.registry")
    except ImportError as exc:
        return None, f"v3 registry unavailable ({exc})"
    brick_dirs = [Path(str(raw)).expanduser() for raw in config.get("brick_paths") or []]
    try:
        return (
            registry_module.Registry(
                brick_dirs, include_entry_points=include_entry_points
            ),
            None,
        )
    except Exception as exc:
        if strict:
            raise
        return None, f"v3 registry failed to load: {exc}"


def _load_registry_for_args(
    args: argparse.Namespace, config: Mapping[str, Any], *, strict: bool = False
) -> tuple[Any | None, str | None]:
    result: tuple[Any | None, str | None] = _call_with_supported_kwargs(
        _load_registry,
        config,
        strict=strict,
        include_entry_points=bool(getattr(args, "allow_plugins", False)),
    )
    return result


def _resolve_run_hooks(args: argparse.Namespace) -> bool:
    allow = bool(getattr(args, "allow_hooks", False))
    deny = bool(getattr(args, "no_hooks", False))
    if allow and deny:
        raise UsageCliError("cannot combine --allow-hooks with --no-hooks")
    return allow


def _require_api() -> Any:
    api = _get_api()
    if api is None:
        raise CliError(
            "the v3 engine (root_bricks.api) is not available in this build; "
            "legacy templates still work, e.g. root-bricks create mern my-app"
        )
    return api


def _list_bricks(api: Any | None, registry: Any | None) -> list[Any]:
    if api is not None and callable(getattr(api, "list_bricks", None)):
        return list(_call_with_supported_kwargs(api.list_bricks, registry=registry) or ())
    if registry is not None:
        return list(registry.all())
    return []


def _list_presets(api: Any | None, registry: Any | None) -> list[Any]:
    if api is not None and callable(getattr(api, "list_presets", None)):
        return list(_call_with_supported_kwargs(api.list_presets, registry=registry) or ())
    if registry is not None:
        return list(registry.presets())
    return []


@dataclass
class _FallbackSpec:
    """ProjectSpec stand-in used only if core.model is unavailable."""

    name: str
    bricks: tuple[str, ...] = ()
    preset: str | None = None
    variables: dict[str, Any] = field(default_factory=dict)
    target_dir: Path | None = None
    answers: dict[str, Any] = field(default_factory=dict)
    defaults: dict[str, Any] = field(default_factory=dict)

    @property
    def target(self) -> Path:
        if self.target_dir is not None:
            return Path(self.target_dir).expanduser()
        return Path.cwd() / self.name


def _make_spec(
    *,
    name: str,
    bricks: Sequence[str],
    preset: str | None,
    variables: dict[str, Any],
    target_dir: Path,
    answers: dict[str, Any],
    defaults: dict[str, Any],
) -> Any:
    """Build a core ProjectSpec (layered variables), or the fallback."""
    kwargs: dict[str, Any] = {
        "name": name,
        "bricks": tuple(bricks),
        "preset": preset,
        "variables": variables,
        "target_dir": target_dir,
        "answers": answers,
        "defaults": defaults,
    }
    try:
        spec_class = importlib.import_module("root_bricks.core.model").ProjectSpec
    except (ImportError, AttributeError):
        return _FallbackSpec(**kwargs)
    parameters: Mapping[str, inspect.Parameter]
    try:
        parameters = inspect.signature(spec_class).parameters
    except (TypeError, ValueError):
        parameters = {}
    if parameters and not any(
        p.kind is inspect.Parameter.VAR_KEYWORD for p in parameters.values()
    ):
        if "answers" not in parameters or "defaults" not in parameters:
            # Older spec shape: fold the lower layers into variables.
            kwargs["variables"] = {**defaults, **answers, **variables}
        kwargs = {key: value for key, value in kwargs.items() if key in parameters}
    return spec_class(**kwargs)


# --------------------------------------------------------------------------
# Answers files and --set values
# --------------------------------------------------------------------------


def _parse_scalar(raw: str) -> Any:
    text = raw.strip()
    lowered = text.lower()
    if lowered in {"true", "yes"}:
        return True
    if lowered in {"false", "no"}:
        return False
    if re.fullmatch(r"[+-]?\d+", text):
        return int(text)
    if re.fullmatch(r"[+-]?(\d+\.\d*|\.\d+)([eE][+-]?\d+)?", text):
        return float(text)
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {"'", '"'}:
        return text[1:-1]
    return text


def _parse_set_flags(items: Sequence[str]) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for item in items:
        key, separator, raw = item.partition("=")
        key = key.strip()
        if not separator or not key:
            raise UsageCliError(
                f"invalid --set value {item!r}: expected key=value, "
                "e.g. --set backend_port=9000"
            )
        values[key] = _parse_scalar(raw)
    return values


def _load_answers(path_text: str) -> tuple[str | None, list[str], dict[str, Any]]:
    """Load an answers file into (preset, bricks, variables).

    Prefers ``core.answers.load_answers_document``; falls back to a local
    JSON/TOML/YAML parser accepting the same flat/document shapes.
    """
    path = Path(path_text).expanduser()
    if not path.is_file():
        raise CliError(f"answers file not found: {path}")
    try:
        answers_module = importlib.import_module("root_bricks.core.answers")
    except ImportError:
        answers_module = None
    if answers_module is not None:
        loader = getattr(answers_module, "load_answers_document", None)
        if callable(loader):
            document = loader(path)
            return (
                getattr(document, "preset", None),
                list(getattr(document, "bricks", ()) or ()),
                dict(getattr(document, "variables", {}) or {}),
            )
    suffix = path.suffix.lower()
    try:
        if suffix == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
        elif suffix == ".toml":
            if sys.version_info >= (3, 11):
                import tomllib
            else:  # Python 3.10
                import tomli as tomllib

            with path.open("rb") as handle:
                data = tomllib.load(handle)
        elif suffix in {".yaml", ".yml"}:
            yaml = importlib.import_module("yaml")
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        else:
            raise UsageCliError(
                f"unsupported answers file type {suffix or '(none)'!r} for {path}: "
                "use .json, .toml, .yaml or .yml"
            )
    except UsageCliError:
        raise
    except Exception as exc:
        raise CliError(f"could not parse answers file {path}: {exc}") from exc
    if data is None:
        return None, [], {}
    if not isinstance(data, Mapping):
        raise CliError(f"answers file {path} must contain a mapping of variables")
    preset = data.get("preset")
    raw_bricks = data.get("bricks") or []
    if isinstance(raw_bricks, str):
        bricks = [part.strip() for part in raw_bricks.split(",") if part.strip()]
    elif isinstance(raw_bricks, Sequence):
        bricks = [str(item) for item in raw_bricks]
    else:
        bricks = []
    nested = data.get("variables")
    if not isinstance(nested, Mapping):
        nested = data.get("answers")
    if isinstance(nested, Mapping):
        variables = dict(nested)
        for key, value in data.items():
            if key not in {"preset", "bricks", "name", "variables", "answers"}:
                variables.setdefault(key, value)
    else:
        variables = {
            key: value
            for key, value in data.items()
            if key not in {"preset", "bricks", "name", "variables", "answers"}
        }
    return (str(preset) if preset else None), bricks, variables


# --------------------------------------------------------------------------
# Selection / spec building for create, plan and diff
# --------------------------------------------------------------------------


@dataclass
class _Selection:
    name: str
    preset: str | None
    bricks: list[str]
    answers: dict[str, Any]
    variables: dict[str, Any]
    defaults: dict[str, Any]
    target: Path
    config: dict[str, Any]
    registry: Any | None
    api: Any


class _NoV3Selection(CliError):
    """No presets/bricks available to prompt from (partial build)."""


def _prompt_io(json_mode: bool) -> tuple[Callable[[str], str], Callable[[str], None]]:
    """Prompt IO that keeps stdout clean in JSON mode (prompts to stderr)."""
    if not json_mode:
        return input, print

    def stderr_input(prompt: str = "") -> str:
        sys.stderr.write(prompt)
        sys.stderr.flush()
        return input()

    def stderr_print(message: str = "") -> None:
        print(message, file=sys.stderr)

    return stderr_input, stderr_print


def _want_prompt(args: argparse.Namespace) -> bool:
    if getattr(args, "interactive", False):
        return True
    return _is_tty() and not getattr(args, "yes", False) and not _json_mode(args)


def _validate_project_name(name: str) -> None:
    from ..core.paths import validate_project_name

    problem = validate_project_name(name)
    if problem is not None:
        raise UsageCliError(
            f"invalid {problem}; use a plain directory name, "
            "e.g. root-bricks create my-app --preset mern"
        )


def _prompt_selection(
    api: Any, registry: Any | None, config: Mapping[str, Any], json_mode: bool
) -> tuple[str | None, list[str]]:
    """Ask the user to pick a preset, or a comma-separated brick list."""
    input_fn, output_fn = _prompt_io(json_mode)
    presets = _list_presets(api, registry)
    bricks = _list_bricks(api, registry)
    if presets:
        output_fn("Presets:")
        for preset in presets:
            output_fn(f"  {preset.name:<24} {preset.description}")
        choices = [str(preset.name) for preset in presets] + ["custom"]
        default = str(config.get("default_preset") or "")
        chosen = prompt_choice(
            "Preset (or 'custom' to pick bricks)",
            choices,
            default=default if default in choices else None,
            input_fn=input_fn,
            output_fn=output_fn,
        )
        if chosen != "custom":
            return chosen, []
    if bricks:
        output_fn("Bricks: " + ", ".join(str(brick.name) for brick in bricks))
        raw = prompt_text(
            "Bricks (comma-separated)", input_fn=input_fn, output_fn=output_fn,
            required=True,
        )
        return None, [part.strip() for part in raw.split(",") if part.strip()]
    raise _NoV3Selection(
        "no v3 presets or bricks are available in this build; "
        "use a legacy template, e.g. root-bricks create mern my-app"
    )


def _collect_prompt_variables(
    api: Any, registry: Any | None, preset: str | None, brick_names: Sequence[str]
) -> list[Any]:
    """Variables worth prompting for, from the selected bricks (+ base)."""
    all_bricks = _list_bricks(api, registry)
    by_name = {str(brick.name): brick for brick in all_bricks}
    names: list[str] = []
    if preset:
        for candidate in _list_presets(api, registry):
            if str(candidate.name) == preset:
                names.extend(str(name) for name in candidate.bricks)
                break
    names.extend(brick_names)
    if "base" in by_name:
        names.append("base")
    variables: list[Any] = []
    seen: set[str] = set()
    for name in names:
        brick = by_name.get(name)
        if brick is None:
            continue
        for variable in getattr(brick, "variables", ()) or ():
            var_name = str(variable.name)
            if var_name in seen or var_name in _DERIVED_VARIABLES:
                continue
            if not getattr(variable, "prompt", "") and not getattr(
                variable, "required", False
            ):
                continue
            seen.add(var_name)
            variables.append(variable)
    return variables


def _build_selection(args: argparse.Namespace, name: str) -> _Selection:
    """Resolve preset/bricks/variables for create/plan/diff.

    Variable layers, low to high: user-config defaults (author/license)
    < preset variables (engine) < answers file < --author/--license/
    --description/--set flags < interactive answers.
    """
    _validate_project_name(name)
    config = load_config()
    api = _require_api()
    registry, _reason = _load_registry_for_args(args, config, strict=True)

    answers_preset: str | None = None
    answers_bricks: list[str] = []
    answers_vars: dict[str, Any] = {}
    if getattr(args, "answers", None):
        answers_preset, answers_bricks, answers_vars = _load_answers(args.answers)

    bricks: list[str] = list(getattr(args, "brick", []) or [])
    for brick_name in answers_bricks:
        if brick_name not in bricks:
            bricks.append(brick_name)
    preset: str | None = getattr(args, "preset", None) or answers_preset
    if preset is None and not bricks:
        configured = config.get("default_preset")
        if isinstance(configured, str) and configured:
            preset = configured

    defaults: dict[str, Any] = {}
    for key in ("author", "license"):
        value = config.get(key)
        if isinstance(value, str) and value:
            defaults[key] = value
    legacy_config_path = getattr(args, "config", None)
    if legacy_config_path:
        legacy_config = _legacy_load_config(legacy_config_path)
        for key in ("author", "license"):
            if legacy_config.get(key):
                defaults[key] = str(legacy_config[key])

    variables: dict[str, Any] = {}
    if getattr(args, "author", ""):
        variables["author"] = args.author
    if getattr(args, "license", ""):
        variables["license"] = args.license
    if getattr(args, "description", ""):
        variables["description"] = args.description
    variables.update(_parse_set_flags(getattr(args, "set_vars", []) or []))

    if preset is None and not bricks:
        if _want_prompt(args):
            preset, bricks = _prompt_selection(api, registry, config, _json_mode(args))
        else:
            raise UsageCliError(
                "a preset or bricks are required: pick --preset <preset> or "
                "--brick <brick> (see root-bricks list), or set default_preset "
                "with: root-bricks config set default_preset <preset>"
            )

    if _want_prompt(args):
        prompt_variables = _collect_prompt_variables(api, registry, preset, bricks)
        if prompt_variables:
            input_fn, output_fn = _prompt_io(_json_mode(args))
            provided = {**defaults, **answers_vars, **variables}
            answered = prompt_for_variables(
                prompt_variables, provided, input_fn=input_fn, output_fn=output_fn
            )
            for key, value in answered.items():
                if key not in provided:
                    variables[key] = value

    target = Path(getattr(args, "output", ".") or ".").expanduser() / name
    return _Selection(
        name=name,
        preset=preset,
        bricks=bricks,
        answers=answers_vars,
        variables=variables,
        defaults=defaults,
        target=target,
        config=config,
        registry=registry,
        api=api,
    )


def _selection_spec(selection: _Selection) -> Any:
    return _make_spec(
        name=selection.name,
        bricks=selection.bricks,
        preset=selection.preset,
        variables=dict(selection.variables),
        target_dir=selection.target,
        answers=dict(selection.answers),
        defaults=dict(selection.defaults),
    )


def _plan_for(args: argparse.Namespace, name: str) -> tuple[_Selection, Any, Any]:
    selection = _build_selection(args, name)
    spec = _selection_spec(selection)
    plan = _call_with_supported_kwargs(
        selection.api.plan_project, spec, registry=selection.registry
    )
    return selection, spec, plan


def _action_rows(plan: Any) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for action in getattr(plan, "actions", ()) or ():
        rows.append(
            {
                "path": str(getattr(action, "path", "")),
                "action": str(getattr(action, "action", "create")),
                "brick": str(getattr(action, "source_brick", "")),
            }
        )
    return rows


def _resolved_brick_names(plan: Any, selection: _Selection) -> list[str]:
    names = getattr(plan, "bricks", None)
    if names:
        return [str(name) for name in names]
    resolution = getattr(plan, "resolution", None)
    resolved = getattr(resolution, "bricks", None)
    if resolved:
        return [str(getattr(brick, "name", brick)) for brick in resolved]
    return list(selection.bricks)


def _plan_data(plan: Any, selection: _Selection) -> dict[str, Any]:
    summary = getattr(plan, "summary", None)
    data: dict[str, Any] = {}
    if callable(summary):
        raw = _jsonable(summary())
        if isinstance(raw, dict):
            data = raw
    rows = _action_rows(plan)
    data.setdefault("name", selection.name)
    data.setdefault("project_name", selection.name)
    data.setdefault("target", str(getattr(plan, "target", selection.target)))
    data.setdefault("preset", selection.preset)
    if not data.get("bricks"):
        data["bricks"] = _resolved_brick_names(plan, selection)
    if rows and not data.get("files"):
        data["files"] = rows
    if rows and not data.get("counts"):
        counts: dict[str, int] = {}
        for row in rows:
            counts[row["action"]] = counts.get(row["action"], 0) + 1
        data["counts"] = counts
    notes = getattr(plan, "notes", ()) or ()
    if notes and not data.get("notes"):
        data["notes"] = [str(note) for note in notes]
    return data


def _plan_human(plan: Any, selection: _Selection, heading: str) -> str:
    data = _plan_data(plan, selection)
    lines = [heading]
    bricks = _resolved_brick_names(plan, selection)
    detail = f"preset {selection.preset}" if selection.preset else "custom bricks"
    lines.append(f"  {detail}: {', '.join(bricks) if bricks else '(none)'}")
    counts = data.get("counts") or {}
    if counts:
        summary = ", ".join(f"{count} {action}" for action, count in counts.items())
        lines.append(f"  files: {summary}")
    for row in _action_rows(plan):
        brick = f" ({row['brick']})" if row["brick"] else ""
        lines.append(f"  {row['action']:<9} {row['path']}{brick}")
    for note in data.get("notes") or []:
        lines.append(f"  note: {note}")
    return "\n".join(lines)


def _diff_text(plan: Any, selection: _Selection) -> str:
    diff = getattr(plan, "diff", None)
    if callable(diff):
        try:
            return str(diff(selection.target))
        except TypeError:
            return str(diff())
    chunks: list[str] = []
    for action in getattr(plan, "actions", ()) or ():
        rel = str(getattr(action, "path", ""))
        content = getattr(action, "content", b"")
        new_text = (
            content.decode("utf-8", errors="replace")
            if isinstance(content, bytes)
            else str(content)
        )
        existing = selection.target / rel
        old_text = (
            existing.read_text(encoding="utf-8", errors="replace")
            if existing.is_file()
            else ""
        )
        if old_text == new_text:
            continue
        chunks.extend(
            difflib.unified_diff(
                old_text.splitlines(keepends=True),
                new_text.splitlines(keepends=True),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
            )
        )
    return "".join(chunks)


def _result_data(result: Any, selection: _Selection) -> dict[str, Any]:
    resolved_bricks = getattr(result, "bricks", None) or selection.bricks
    lockfile = getattr(result, "lockfile_path", None)
    return {
        "name": selection.name,
        "preset": selection.preset,
        "bricks": [str(b) for b in resolved_bricks],
        "target": str(getattr(result, "target", selection.target)),
        "written": [str(path) for path in getattr(result, "written", ()) or ()],
        "skipped": [str(path) for path in getattr(result, "skipped", ()) or ()],
        "manifest_path": str(getattr(result, "manifest_path", "")) or None,
        "lockfile_path": str(lockfile) if lockfile else None,
        "hooks_run": [str(hook) for hook in getattr(result, "hooks_run", ()) or ()],
        "skipped_hooks": int(getattr(result, "skipped_hooks", 0) or 0),
    }


# --------------------------------------------------------------------------
# Legacy (v2 template) create — compat surface, do not break
# --------------------------------------------------------------------------


def _legacy_create(
    args: argparse.Namespace,
    template: str,
    name: str,
    *,
    author: str = "",
    license_name: str = "",
    git: bool | None = None,
) -> int:
    legacy_config = _legacy_load_config(getattr(args, "config", None))
    template = template or str(legacy_config.get("template") or "")
    user_config = load_config()
    author = (
        author
        or getattr(args, "author", "")
        or str(legacy_config.get("author") or "")
        or str(user_config.get("author") or "")
    )
    license_name = (
        license_name
        or getattr(args, "license", "")
        or str(legacy_config.get("license") or "")
        or str(user_config.get("license") or "")
        or "MIT"
    )
    use_git = bool(
        git if git is not None else getattr(args, "git", False) or legacy_config.get("git")
    )
    result = _legacy_create_project(
        template,
        name,
        parent=getattr(args, "output", ".") or ".",
        author=author,
        license_name=license_name,
        description=getattr(args, "description", "") or "",
        dry_run=bool(getattr(args, "dry_run", False)),
        force=bool(getattr(args, "force", False)),
        git=use_git,
        custom_template_dir=getattr(args, "template_dir", None),
    )
    files = [path.relative_to(result.root.parent).as_posix() for path in result.files]
    data: dict[str, Any] = {
        "name": name,
        "template": result.template,
        "kind": "legacy-template",
        "target": str(result.root),
        "dry_run": bool(result.dry_run),
        "created": not result.dry_run,
        "files": files,
        "notes": list(result.notes),
    }
    if result.dry_run:
        lines = [f"Dry run — would create {result.root} from template '{result.template}':"]
        lines.extend(f"  {path}" for path in files)
        lines.append("Nothing was written.")
        emit(data, "\n".join(lines), _json_mode(args))
        return 0
    lines = [
        f"Created {result.root} from template '{result.template}' "
        f"({len(result.files)} files)."
    ]
    lines.extend(f"  note: {note}" for note in result.notes)
    steps = [
        note
        for note in result.notes
        if not note.startswith(("git", "Initialised", "cd "))
    ]
    if steps:
        lines.append("\nNext steps:")
        lines.extend(f"  cd {name} && {step}" for step in steps)
    emit(data, "\n".join(lines), _json_mode(args))
    return 0


def _legacy_wizard(args: argparse.Namespace, name: str = "") -> int:
    input_fn, output_fn = _prompt_io(_json_mode(args))
    output_fn("root_bricks create wizard (Ctrl+C to cancel)\n")
    for template_info in _legacy_list_templates():
        output_fn(f"  {template_info.name:<16} {template_info.description}")
    template = prompt_text(
        "\nTemplate", "mern", input_fn=input_fn, output_fn=output_fn
    )
    name = name or prompt_text(
        "Project name", input_fn=input_fn, output_fn=output_fn, required=True
    )
    author = prompt_text("Author", input_fn=input_fn, output_fn=output_fn)
    license_name = prompt_text(
        "License (MIT/Apache-2.0/GPL-3.0/none)",
        getattr(args, "license", "") or "MIT",
        input_fn=input_fn,
        output_fn=output_fn,
    )
    git = prompt_confirm(
        "Initialise git?", False, input_fn=input_fn, output_fn=output_fn
    )
    return _legacy_create(
        args, template, name, author=author, license_name=license_name, git=git
    )


# --------------------------------------------------------------------------
# create / plan / diff
# --------------------------------------------------------------------------


def _cmd_create_v3(args: argparse.Namespace, name: str) -> int:
    run_hooks = _resolve_run_hooks(args)
    selection = _build_selection(args, name)
    spec = _selection_spec(selection)
    if getattr(args, "dry_run", False):
        plan = _call_with_supported_kwargs(
            selection.api.plan_project, spec, registry=selection.registry
        )
        data = _plan_data(plan, selection)
        data.update({"dry_run": True, "created": False})
        human = _plan_human(
            plan, selection, f"Dry run — would create {selection.target}:"
        )
        emit(data, human + "\nNothing was written.", _json_mode(args))
        return 0
    try:
        result = _call_with_supported_kwargs(
            selection.api.create_project,
            spec,
            force=bool(getattr(args, "force", False)),
            run_hooks=run_hooks,
            registry=selection.registry,
        )
    except Exception as exc:
        partial = getattr(exc, "result", None)
        if partial is None:
            raise
        # Files landed but a later step (a hook) failed: report both.
        data = _result_data(partial, selection)
        data.update(
            {
                "created": True,
                "error": str(exc),
                "exit_code": int(getattr(exc, "exit_code", 1) or 1),
            }
        )
        human = (
            f"Created {data['target']} ({len(data['written'])} files written), "
            "but a post-create step failed."
        )
        if _json_mode(args):
            emit(data, human, True)
        else:
            emit(data, human, False)
            emit_error(str(exc), data["exit_code"], False)
        return int(data["exit_code"])
    data = _result_data(result, selection)
    data.update({"dry_run": False, "created": True})
    lines = [f"Created {data['target']} ({len(data['written'])} files written)."]
    if data["bricks"]:
        lines.append(f"  bricks: {', '.join(data['bricks'])}")
    if data["skipped"]:
        lines.append(f"  skipped {len(data['skipped'])} unchanged file(s).")
    if data["hooks_run"]:
        lines.append(f"  hooks run: {', '.join(data['hooks_run'])}")
    if data["skipped_hooks"]:
        lines.append(
            f"  skipped {data['skipped_hooks']} post_apply hook(s) "
            "(re-run with --allow-hooks to run trusted brick hooks)."
        )
    target_path = Path(data["target"])
    target_str = f'"{target_path}"' if " " in str(target_path) else str(target_path)
    manifest_file = target_path / ".root-bricks" / "manifest.json"
    if manifest_file.is_file():
        try:
            manifest_data = json.loads(manifest_file.read_text(encoding="utf-8"))
            variables = manifest_data.get("variables") or {}
            wiring_bits: list[str] = []
            for key in sorted(variables):
                val = variables[key]
                if val == "***":
                    continue
                if key.endswith("_port") or key.endswith("_url") or key == "cors_origins":
                    wiring_bits.append(f"{key}={val}")
            if wiring_bits:
                lines.append("  wiring: " + ", ".join(wiring_bits))
        except (OSError, json.JSONDecodeError):
            pass
    lines.append("")
    lines.append("Next steps:")
    lines.append(f"  cd {target_str}")
    if (target_path / ".env.example").is_file():
        if os.name == "nt":
            lines.append("  Copy-Item .env.example .env")
        else:
            lines.append("  cp .env.example .env")
    lines.append("  root-bricks explain --project .")
    lines.append("  root-bricks validate .")
    emit(data, "\n".join(lines), _json_mode(args))
    return 0


def _cmd_create(args: argparse.Namespace) -> int:
    _resolve_run_hooks(args)
    first: str | None = getattr(args, "first", None)
    second: str | None = getattr(args, "second", None)
    v3_flags = bool(
        getattr(args, "preset", None)
        or getattr(args, "brick", None)
        or getattr(args, "answers", None)
        or getattr(args, "set_vars", None)
    )
    if first and second:
        if v3_flags:
            raise UsageCliError(
                "two positionals select the legacy template form "
                "(create <template> <name>) and cannot be combined with "
                "--preset/--brick/--answers/--set; use create <name> --preset ..."
            )
        return _legacy_create(args, first, second)
    if first:
        try:
            return _cmd_create_v3(args, first)
        except _NoV3Selection:
            if _want_prompt(args):
                return _legacy_wizard(args, name=first)
            raise
    if _want_prompt(args):
        config = load_config()
        api = _get_api()
        registry, _reason = _load_registry_for_args(args, config)
        if api is not None and (_list_presets(api, registry) or _list_bricks(api, registry)):
            input_fn, output_fn = _prompt_io(_json_mode(args))
            output_fn("root_bricks create wizard (Ctrl+C to cancel)\n")
            name = prompt_text(
                "Project name", input_fn=input_fn, output_fn=output_fn, required=True
            )
            return _cmd_create_v3(args, name)
        return _legacy_wizard(args)
    raise UsageCliError(
        "project name is required in non-interactive mode, e.g. "
        "root-bricks create my-app --preset fastapi-api "
        "(or legacy: root-bricks create mern my-app)"
    )


def _require_name(args: argparse.Namespace, command: str) -> str:
    name: str | None = getattr(args, "name", None)
    if not name:
        raise UsageCliError(
            f"project name is required, e.g. root-bricks {command} my-app "
            "--preset fastapi-api"
        )
    return name


def _cmd_plan(args: argparse.Namespace) -> int:
    name = _require_name(args, "plan")
    selection, _spec, plan = _plan_for(args, name)
    data = _plan_data(plan, selection)
    data["command"] = "plan"
    human = _plan_human(plan, selection, f"Plan for {selection.target}:")
    emit(data, human, _json_mode(args))
    return 0


def _cmd_diff(args: argparse.Namespace) -> int:
    name = _require_name(args, "diff")
    selection, _spec, plan = _plan_for(args, name)
    text = _diff_text(plan, selection)
    changed = [
        row["path"] for row in _action_rows(plan) if row["action"] != "unchanged"
    ]
    data: dict[str, Any] = {
        "command": "diff",
        "name": selection.name,
        "target": str(selection.target),
        "preset": selection.preset,
        "bricks": _resolved_brick_names(plan, selection),
        "changed_files": changed,
        "diff": text,
    }
    human = text.rstrip("\n") if text.strip() else (
        f"No differences — {selection.target} already matches the plan."
    )
    emit(data, human, _json_mode(args))
    return 0


# --------------------------------------------------------------------------
# list / info
# --------------------------------------------------------------------------


def _matches(query: str, *values: Any) -> bool:
    needle = query.strip().lower()
    if not needle:
        return True
    for value in values:
        if isinstance(value, (list, tuple, set, frozenset)):
            if any(needle in str(item).lower() for item in value):
                return True
        elif needle in str(value).lower():
            return True
    return False


def _cmd_list(args: argparse.Namespace) -> int:
    config = load_config()
    api = _get_api()
    registry, registry_error = _load_registry_for_args(args, config)
    bricks = _list_bricks(api, registry)
    presets = _list_presets(api, registry)
    templates = _legacy_list_templates()
    category = (getattr(args, "category", None) or "").strip().lower()
    search = getattr(args, "search", None) or ""
    if category:
        bricks = [b for b in bricks if str(getattr(b, "category", "")).lower() == category]
        presets = []
        templates = []
    if search:
        bricks = [
            b for b in bricks
            if _matches(search, b.name, b.description, getattr(b, "category", ""),
                        getattr(b, "tags", ()), getattr(b, "provides", ()))
        ]
        presets = [
            p for p in presets
            if _matches(search, p.name, p.description, getattr(p, "bricks", ()))
        ]
        templates = [t for t in templates if _matches(search, t.name, t.description)]
    data: dict[str, Any] = {
        "bricks": [_brick_dict(brick) for brick in bricks],
        "presets": [_preset_dict(preset) for preset in presets],
        "legacy_templates": [_legacy_dict(template) for template in templates],
        "registry_available": registry is not None,
    }
    if registry_error:
        data["registry_error"] = registry_error
    lines: list[str] = ["Bricks:"]
    if bricks:
        for brick in bricks:
            tags = getattr(brick, "tags", ()) or ()
            suffix = f"  [{', '.join(str(tag) for tag in tags)}]" if tags else ""
            lines.append(
                f"  {brick.name:<20} {getattr(brick, 'category', ''):<10} "
                f"v{getattr(brick, 'version', '?')}  {brick.description}{suffix}"
            )
    elif registry_error and not category and not search:
        lines.append(f"  (unavailable: {registry_error})")
    else:
        lines.append("  (none match)")
    if not category:
        lines.append("\nPresets:")
        if presets:
            for preset in presets:
                members = ", ".join(str(name) for name in getattr(preset, "bricks", ()))
                lines.append(f"  {preset.name:<24} {preset.description}")
                lines.append(f"  {'':<24} bricks: {members}")
        else:
            lines.append("  (none match)")
        lines.append("\nLegacy templates:")
        if templates:
            for template in templates:
                lines.append(f"  {template.name:<20} {template.description}")
        else:
            lines.append("  (none match)")
    lines.append(
        "\nCreate one with: root-bricks create <name> --preset <preset>"
        "\n             or: root-bricks create <template> <name>"
    )
    emit(data, "\n".join(lines), _json_mode(args))
    return 0


def _info_human(data: Mapping[str, Any]) -> str:
    kind = str(data.get("kind", "brick"))
    title = {"brick": "Brick", "preset": "Preset"}.get(kind, "Legacy template")
    lines = [f"{title}: {data.get('name', '')}"]
    if data.get("description"):
        lines.append(f"  {data['description']}")
    for key in ("version", "category", "source", "files"):
        if data.get(key) not in (None, "", []):
            lines.append(f"  {key}: {data[key]}")
    for key in ("bricks", "requires", "conflicts", "provides", "exclusive", "tags", "notes"):
        values = data.get(key)
        if values:
            lines.append(f"  {key}: {', '.join(str(value) for value in values)}")
    variables = data.get("variables")
    if isinstance(variables, Mapping) and variables:
        lines.append("  variables:")
        lines.extend(f"    {key} = {value!r}" for key, value in variables.items())
    elif isinstance(variables, list) and variables:
        lines.append("  variables:")
        for variable in variables:
            if not isinstance(variable, Mapping):
                continue
            bits = [str(variable.get("type", "str"))]
            if "default" in variable:
                bits.append(f"default {variable['default']!r}")
            if variable.get("required"):
                bits.append("required")
            if variable.get("choices"):
                bits.append("choices: " + "/".join(str(c) for c in variable["choices"]))
            prompt = variable.get("prompt") or variable.get("description") or ""
            lines.append(
                f"    {variable.get('name', '')} ({', '.join(bits)})"
                + (f" — {prompt}" if prompt else "")
            )
    hooks = data.get("hooks")
    if isinstance(hooks, Mapping) and hooks:
        lines.append("  hooks:")
        for event, commands in hooks.items():
            lines.append(f"    {event}: {'; '.join(str(cmd) for cmd in commands)}")
    if kind == "preset":
        lines.append(f"\nCreate with: root-bricks create <name> --preset {data.get('name')}")
    elif kind == "brick":
        lines.append(f"\nCreate with: root-bricks create <name> --brick {data.get('name')}")
    else:
        lines.append(f"\nCreate with: root-bricks create {data.get('name')} <name>")
    return "\n".join(lines)


def _cmd_info(args: argparse.Namespace) -> int:
    name: str | None = getattr(args, "name", None)
    if not name:
        raise UsageCliError(
            "a brick, preset or template name is required, "
            "e.g. root-bricks info fastapi"
        )
    config = load_config()
    api = _get_api()
    registry, registry_error = _load_registry_for_args(args, config)
    for brick in _list_bricks(api, registry):
        if str(brick.name) == name:
            data = _brick_dict(brick)
            emit(data, _info_human(data), _json_mode(args))
            return 0
    for preset in _list_presets(api, registry):
        if str(preset.name) == name:
            data = _preset_dict(preset)
            emit(data, _info_human(data), _json_mode(args))
            return 0
    for template in _legacy_list_templates():
        if template.name == name:
            data = _legacy_dict(template)
            emit(data, _info_human(data), _json_mode(args))
            return 0
    hint = f" ({registry_error})" if registry_error else ""
    raise CliError(
        f"unknown brick, preset or template {name!r}{hint}; "
        "see root-bricks list"
    )


# --------------------------------------------------------------------------
# validate / doctor / config / version
# --------------------------------------------------------------------------


def _validate_brick_path(path: Path) -> Any:
    api = _require_api()
    validate = getattr(api, "validate_brick", None)
    if not callable(validate):
        raise CliError("the v3 engine does not provide validate_brick in this build")
    return validate(path)


def _cmd_validate(args: argparse.Namespace) -> int:
    raw_path: str | None = getattr(args, "path", None)
    if raw_path is None:
        config = load_config()
        api = _require_api()
        registry, registry_error = _load_registry_for_args(args, config, strict=True)
        bricks = _list_bricks(api, registry)
        if not bricks:
            raise CliError(
                "no builtin bricks found to validate"
                + (f" ({registry_error})" if registry_error else "")
            )
        results: list[dict[str, Any]] = []
        lines: list[str] = []
        failures = 0
        for brick in bricks:
            try:
                _validate_brick_path(Path(brick.path))
            except Exception as exc:
                failures += 1
                results.append({"name": str(brick.name), "ok": False, "error": str(exc)})
                lines.append(f"  {brick.name:<20} FAIL — {exc}")
            else:
                results.append({"name": str(brick.name), "ok": True})
                lines.append(f"  {brick.name:<20} OK")
        data: dict[str, Any] = {
            "kind": "builtin-bricks",
            "ok": failures == 0,
            "bricks": results,
        }
        heading = f"Validating {len(bricks)} builtin bricks:"
        footer = (
            "All builtin bricks OK."
            if failures == 0
            else f"{failures} brick(s) failed validation."
        )
        emit(data, "\n".join([heading, *lines, footer]), _json_mode(args))
        return 0 if failures == 0 else 3

    path = Path(raw_path).expanduser()
    if (path / "brick.toml").is_file():
        brick = _validate_brick_path(path)
        data = {
            "kind": "brick",
            "path": str(path),
            "ok": True,
            "brick": _brick_dict(brick),
        }
        human = (
            f"{path}: OK — brick '{brick.name}' v{getattr(brick, 'version', '?')} "
            f"({getattr(brick, 'category', '')}) is valid."
        )
        emit(data, human, _json_mode(args))
        return 0
    if (path / ".root-bricks" / "manifest.json").is_file() or (
        path / ".root-bricks"
    ).is_dir():
        allow_modified = bool(getattr(args, "allow_modified", False))
        checks = project_checks(path, allow_modified=allow_modified)
        problems = [
            f"{check.name}: {check.detail}" for check in checks if check.status == "fail"
        ]
        warnings = [
            f"{check.name}: {check.detail}" for check in checks if check.status == "warn"
        ]
        data = {
            "kind": "project",
            "path": str(path),
            "ok": not problems,
            "allow_modified": allow_modified,
            "problems": problems,
            "warnings": warnings,
            "checks": [check.to_dict() for check in checks],
        }
        if problems:
            lines = [f"{path}: {len(problems)} problem(s)"]
            lines.extend(f"  - {problem}" for problem in problems)
            if warnings:
                lines.append(f"{len(warnings)} warning(s):")
                lines.extend(f"  - {warning}" for warning in warnings)
            emit(data, "\n".join(lines), _json_mode(args))
            return 3
        if warnings:
            lines = [f"{path}: OK with {len(warnings)} warning(s)"]
            lines.extend(f"  - {warning}" for warning in warnings)
            emit(data, "\n".join(lines), _json_mode(args))
            return 0
        emit(
            data,
            f"{path}: OK — manifest readable and lockfile hashes match.",
            _json_mode(args),
        )
        return 0
    problems = _legacy_validate_project(path)
    data = {"kind": "legacy-project", "path": str(path), "ok": not problems,
            "problems": problems}
    if problems:
        lines = [f"{path}: {len(problems)} problem(s)"]
        lines.extend(f"  - {problem}" for problem in problems)
        emit(data, "\n".join(lines), _json_mode(args))
        return 1
    emit(
        data,
        f"{path}: OK — README, .gitignore, JSON and Python syntax all check out.",
        _json_mode(args),
    )
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    positional: str | None = getattr(args, "project_path", None)
    flag: str | None = getattr(args, "project", None)
    if positional and flag and positional != flag:
        raise UsageCliError("pass the project directory once: doctor --project DIR")
    target_text = flag or positional
    report = run_doctor(
        Path(target_text).expanduser() if target_text else None,
        include_entry_points=bool(getattr(args, "allow_plugins", False)),
    )
    data = report.to_dict()
    if target_text:
        data["project"] = target_text
    emit(data, report.render(), _json_mode(args))
    return 0 if report.ok else 1


def _cmd_config(args: argparse.Namespace) -> int:
    action: str = getattr(args, "action", None) or "list"
    key: str | None = getattr(args, "key", None)
    value_parts: list[str] = list(getattr(args, "value", []) or [])
    path = _config_path()
    if action == "list":
        if key or value_parts:
            raise UsageCliError("usage: root-bricks config list")
        config = load_config()
        data = {"path": str(path), "config": _jsonable(config)}
        lines = [f"# {path}"]
        if config:
            for name in KNOWN_KEYS:
                if name in config:
                    lines.append(f"{name} = {format_config_value(config[name])}")
            for name in sorted(config):
                if name not in KNOWN_KEYS:
                    lines.append(f"{name} = {format_config_value(config[name])}")
        else:
            lines.append("(no config set)")
            lines.append(
                "Set one with: root-bricks config set author \"Your Name\" "
                f"(keys: {', '.join(KNOWN_KEYS)})"
            )
        emit(data, "\n".join(lines), _json_mode(args))
        return 0
    if action == "get":
        if not key or value_parts:
            raise UsageCliError("usage: root-bricks config get KEY")
        if key not in KNOWN_KEYS:
            raise UsageCliError(
                f"unknown config key {key!r}. Known keys: {', '.join(KNOWN_KEYS)}"
            )
        config = load_config()
        if key not in config:
            raise CliError(
                f"config key {key!r} is not set (in {path}); "
                f"set it with: root-bricks config set {key} VALUE"
            )
        data = {"path": str(path), "key": key, "value": _jsonable(config[key])}
        emit(data, format_config_value(config[key]), _json_mode(args))
        return 0
    if action == "set":
        if not key or not value_parts:
            raise UsageCliError("usage: root-bricks config set KEY VALUE")
        try:
            value = parse_config_value(key, " ".join(value_parts))
        except ValueError as exc:
            raise UsageCliError(str(exc)) from exc
        config = load_config()
        config[key] = value
        saved = _save_config(config)
        data = {"path": str(saved), "key": key, "value": _jsonable(value)}
        emit(data, f"{key} = {format_config_value(value)}", _json_mode(args))
        return 0
    raise UsageCliError(
        f"unknown config action {action!r}: use list, get or set, "
        "e.g. root-bricks config set author \"Your Name\""
    )


def _cmd_version(args: argparse.Namespace) -> int:
    data = {"name": "root-bricks", "version": __version__}
    emit(data, f"root-bricks {__version__}", _json_mode(args))
    return 0


def _cmd_add(args: argparse.Namespace) -> int:
    from ..core.add import add_bricks as _run_add

    run_hooks = _resolve_run_hooks(args)
    bricks = list(getattr(args, "bricks", ()) or ())
    if not bricks:
        raise UsageCliError(
            "specify at least one brick to add, e.g. root-bricks add redis"
        )
    target = Path(getattr(args, "project", None) or ".").resolve()
    config = load_config()
    registry, reg_error = _load_registry_for_args(args, config, strict=True)
    if registry is None:
        raise CliError(reg_error or "brick registry is unavailable in this build")

    answers_vars: dict[str, Any] = {}
    if getattr(args, "answers", None):
        _, _, answers_vars = _load_answers(args.answers)
    cli_vars = _parse_set_flags(getattr(args, "set_values", ()) or ())

    dry_run = bool(getattr(args, "dry_run", False))
    show_diff = bool(getattr(args, "diff", False))
    result = _run_add(
        target,
        bricks,
        variables=cli_vars,
        answers=answers_vars,
        dry_run=dry_run or show_diff,
        force=bool(getattr(args, "force", False)),
        run_hooks=run_hooks,
        prune=bool(getattr(args, "prune", False)),
        registry=registry,
    )
    data = result.to_dict(include_diff=show_diff)
    if show_diff:
        diff_text = data.get("diff") or ""
        human = diff_text.rstrip() or "No changes."
        if result.notes:
            human += "\n" + "\n".join(f"note: {note}" for note in result.notes)
        emit(data, human, _json_mode(args))
        return 0
    if result.dry_run:
        counts = data.get("counts", {})
        lines = [f"Dry run -- would update {result.target}:"]
        if result.added_bricks:
            lines.append(f"  adding: {', '.join(result.added_bricks)}")
        else:
            lines.append("  adding: (already present)")
        lines.append(f"  resolved bricks: {', '.join(result.resolved_bricks)}")
        lines.append(
            f"  files: {counts.get('create', 0)} create, "
            f"{counts.get('overwrite', 0)} overwrite, "
            f"{counts.get('unchanged', 0)} unchanged, "
            f"{counts.get('skip', 0)} skip"
        )
        if result.orphaned:
            lines.append(f"  orphaned: {', '.join(result.orphaned)}")
        for note in result.notes:
            lines.append(f"  note: {note}")
        lines.append("Nothing was written.")
        emit(data, "\n".join(lines), _json_mode(args))
        return 0

    lines = [f"Updated {result.target} ({len(result.written)} file(s) written)."]
    if result.added_bricks:
        lines.append(f"  added: {', '.join(result.added_bricks)}")
    else:
        lines.append("  no new bricks added (already present).")
    lines.append(f"  resolved bricks: {', '.join(result.resolved_bricks)}")
    if result.skipped:
        lines.append(f"  skipped {len(result.skipped)} unchanged file(s).")
    if result.pruned:
        lines.append(f"  pruned {len(result.pruned)} orphaned file(s).")
    if result.hooks_run:
        lines.append(f"  hooks run: {', '.join(result.hooks_run)}")
    for note in result.notes:
        lines.append(f"  note: {note}")
    emit(data, "\n".join(lines), _json_mode(args))
    return 0


def _cmd_explain(args: argparse.Namespace) -> int:
    from ..core.add import reconstruct_answers
    from ..core.explain import build_registry_graph, explain_selection
    from ..core.manifest import read_manifest
    from ..core.model import ProjectSpec

    config = load_config()
    registry, reg_error = _load_registry_for_args(args, config, strict=True)
    if registry is None:
        raise CliError(reg_error or "brick registry is unavailable in this build")

    want_all = bool(getattr(args, "all", False))
    project_arg: str | None = getattr(args, "project", None)
    pos_name: str | None = getattr(args, "name", None)
    preset = getattr(args, "preset", None)
    bricks = list(getattr(args, "brick", ()) or ())
    answers_arg = getattr(args, "answers", None)
    set_values = getattr(args, "set_values", ()) or ()
    has_selection = bool(preset or bricks or answers_arg or set_values)

    if want_all and project_arg:
        raise UsageCliError("cannot combine --all with --project")
    if (want_all or project_arg) and (has_selection or pos_name):
        raise UsageCliError(
            "cannot combine --all/--project with name, --preset, --brick, --answers, or --set"
        )

    if want_all:
        report = build_registry_graph(registry)
    elif project_arg:
        target = Path(project_arg).resolve()
        manifest = read_manifest(target)
        if manifest is None:
            raise UsageCliError(
                f"{target}: missing .root-bricks/manifest.json; "
                "use --preset or --brick to explain an ungenerated stack"
            )
        raw_bricks = manifest.get("bricks")
        brick_names = tuple(
            str(entry["name"])
            for entry in (raw_bricks if isinstance(raw_bricks, list) else [])
            if isinstance(entry, dict) and "name" in entry
        )
        raw_preset = manifest.get("preset")
        preset_names = {p.name for p in registry.presets()}
        proj_preset = (
            str(raw_preset)
            if isinstance(raw_preset, str) and raw_preset in preset_names
            else None
        )
        secret_names = frozenset(
            var.name
            for bname in brick_names
            if bname in registry
            for var in registry.get(bname).variables
            if var.secret
        )
        answers = reconstruct_answers(manifest, secret_names=secret_names)
        spec = ProjectSpec(
            name=str(manifest.get("project_name") or target.name),
            bricks=brick_names,
            preset=proj_preset,
            answers=answers,
            target_dir=target,
        )
        report = explain_selection(spec, registry)
    else:
        answers_vars: dict[str, Any] = {}
        if answers_arg:
            ans_preset, ans_bricks, answers_vars = _load_answers(answers_arg)
            preset = preset or ans_preset
            bricks = [*ans_bricks, *bricks]
        cli_vars = _parse_set_flags(set_values)
        if not preset and not bricks:
            if pos_name:
                raise UsageCliError(
                    f"got project name {pos_name!r} without --preset or --brick; "
                    "use `root-bricks explain --all` for the full registry graph"
                )
            report = build_registry_graph(registry)
        else:
            name = pos_name or "demo-app"
            _validate_project_name(name)
            spec = ProjectSpec(
                name=name,
                bricks=tuple(bricks),
                preset=preset,
                variables=cli_vars,
                answers=answers_vars,
                target_dir=Path.cwd() / name,
            )
            report = explain_selection(spec, registry)

    fmt = getattr(args, "format", "ascii") or "ascii"
    if _json_mode(args) or fmt == "json":
        emit(report.to_dict(), report.to_ascii().rstrip(), True)
        return 0
    if fmt == "mermaid":
        sys.stdout.write(report.to_mermaid())
        return 0
    sys.stdout.write(report.to_ascii())
    return 0


def _cmd_schema(args: argparse.Namespace) -> int:
    from .schema import build_schema

    target = getattr(args, "target", "all") or "all"
    config = load_config()
    registry = (
        _load_registry_for_args(args, config, strict=False)[0]
        if target == "catalog"
        else None
    )
    parser = build_parser(json_mode=_json_mode(args))
    try:
        payload = build_schema(target, parser=parser, registry=registry)
    except ValueError as exc:
        raise UsageCliError(str(exc)) from exc
    out_file: str | None = getattr(args, "out", None)
    text = json.dumps(payload, indent=2, sort_keys=False) + "\n"
    if out_file:
        dest = Path(out_file)
        tmp_path: Path | None = None
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=dest.parent,
                prefix=f".{dest.name}.",
                suffix=".tmp",
                delete=False,
                mode="w",
                encoding="utf-8",
                newline="\n",
            ) as handle:
                tmp_path = Path(handle.name)
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, dest)
        except OSError as exc:
            raise CliError(
                f"could not write schema to {dest}: {exc}", exit_code=1
            ) from exc
        finally:
            if tmp_path is not None:
                with contextlib.suppress(OSError):
                    tmp_path.unlink(missing_ok=True)
        if _json_mode(args):
            emit({"target": target, "out": str(dest), "written": True}, "", True)
        else:
            sys.stdout.write(f"Wrote schema ({target}) to {dest}\n")
        return 0
    sys.stdout.write(text)
    return 0


# --------------------------------------------------------------------------
# Parser and entry point
# --------------------------------------------------------------------------


def _add_selection_flags(parser: argparse.ArgumentParser, *, create: bool) -> None:
    parser.add_argument("--preset", default=None, metavar="PRESET",
                        help="Preset to create from (see: root-bricks list)")
    parser.add_argument("--brick", action="append", default=[], metavar="BRICK",
                        help="Brick to include (repeatable)")
    parser.add_argument("--answers", default=None, metavar="FILE",
                        help="Answers file (.yaml/.json/.toml) with variables")
    parser.add_argument("--set", action="append", default=[], dest="set_vars",
                        metavar="KEY=VALUE", help="Set a variable (repeatable)")
    parser.add_argument("--output", "-o", default=".", metavar="DIR",
                        help="Parent directory (default: current directory)")
    parser.add_argument("--yes", "-y", action="store_true",
                        help="Never prompt; use defaults")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Prompt for variables even without a terminal check")
    parser.add_argument("--author", default="", help="Author name for README/LICENSE")
    parser.add_argument("--license", default="",
                        help="Licence (MIT/Apache-2.0/GPL-3.0/proprietary)")
    parser.add_argument("--description", default="",
                        help="One-line project description")
    if create:
        parser.add_argument("--dry-run", action="store_true",
                            help="Show what would be created, write nothing")
        parser.add_argument("--force", action="store_true",
                            help="Overwrite differing existing files")
        parser.add_argument("--allow-hooks", action="store_true",
                            help="Allow executing post_apply hooks from trusted bricks")
        parser.add_argument("--no-hooks", action="store_true",
                            help="Skip post_apply hooks (default)")
        parser.add_argument("--git", action="store_true",
                            help="Initialise a git repository (legacy templates)")
        parser.add_argument("--template-dir", default=None, metavar="DIR",
                            help="Custom legacy template directory")
        parser.add_argument("--config", default=None, metavar="FILE",
                            help="Legacy config file with author/license defaults")


def build_parser(json_mode: bool = False) -> argparse.ArgumentParser:
    """Build the v3 argument parser (``--json`` works before/after commands)."""
    common = _Parser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                        help="Machine-readable JSON output")
    plugin_opt = _Parser(add_help=False)
    plugin_opt.add_argument(
        "--allow-plugins",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Allow loading installed root_bricks.bricks entry-point plugins",
    )
    parser = _Parser(prog="root-bricks", description=HELP)
    parser.json_mode = json_mode
    parser.add_argument("--json", action="store_true", default=False,
                        help="Machine-readable JSON output")
    parser.add_argument(
        "--allow-plugins",
        action="store_true",
        default=False,
        help="Allow loading installed root_bricks.bricks entry-point plugins",
    )
    parser.add_argument("--version", "-V", action="version",
                        version=f"root-bricks {__version__}")
    sub = parser.add_subparsers(dest="command", parser_class=_Parser)

    def add(
        name: str, *, allow_plugins: bool = False, **kwargs: Any
    ) -> argparse.ArgumentParser:
        parents = [common, plugin_opt] if allow_plugins else [common]
        child = sub.add_parser(name, parents=parents, **kwargs)
        child.json_mode = json_mode
        return child

    create = add(
        "create", aliases=["init", "new"],
        allow_plugins=True,
        help="Create a project from a preset, bricks, or a legacy template",
        description="Create a project. One positional + --preset/--brick is "
                    "the v3 form; two positionals (<template> <name>) is the "
                    "legacy template form.",
    )
    create.add_argument("first", nargs="?", metavar="NAME_OR_TEMPLATE",
                        help="Project name (v3) or legacy template name")
    create.add_argument("second", nargs="?", metavar="NAME",
                        help="Project name (legacy template form only)")
    _add_selection_flags(create, create=True)

    listing = add("list", aliases=["ls"], allow_plugins=True,
                  help="Show bricks, presets, legacy templates")
    listing.add_argument("--category", default=None, metavar="CATEGORY",
                         help="Only bricks in this category (backend, frontend, ...)")
    listing.add_argument("--search", default=None, metavar="QUERY",
                         help="Filter by name, description or tag")

    info = add("info", allow_plugins=True, help="Show brick / preset / template details")
    info.add_argument("name", nargs="?", help="Brick, preset or template name")

    add_cmd = add("add", allow_plugins=True,
                  help="Add one or more bricks into an existing v3 project")
    add_cmd.add_argument("bricks", nargs="+", metavar="BRICK",
                         help="Brick name(s) to add")
    add_cmd.add_argument("-C", "--project", default=".", metavar="DIR",
                         help="Target project directory (default: .)")
    add_cmd.add_argument("--answers", default=None, metavar="FILE",
                         help="Answers file (.yaml/.json/.toml) with extra variables")
    add_cmd.add_argument("--set", dest="set_values", action="append", default=[],
                         metavar="KEY=VALUE", help="Set a variable (repeatable)")
    add_cmd.add_argument("--dry-run", action="store_true",
                         help="Preview changes without writing")
    add_cmd.add_argument("--diff", action="store_true",
                         help="Show unified diff without writing")
    add_cmd.add_argument("--prune", action="store_true",
                         help="Delete unmodified managed files dropped from the plan")
    add_cmd.add_argument("--force", action="store_true",
                         help="Overwrite user-edited files (and modified orphans with --prune)")
    add_cmd.add_argument("--allow-hooks", action="store_true",
                         help="Allow executing post_apply hooks from trusted bricks")
    add_cmd.add_argument("--no-hooks", action="store_true",
                         help="Do not run post_apply hooks (default)")

    explain = add("explain", aliases=["graph"], allow_plugins=True,
                  help="Show brick dependency graph and wiring summary")
    explain.add_argument("name", nargs="?", default=None,
                         help="Optional project name (defaults to demo-app)")
    explain.add_argument("-C", "--project", default=None, metavar="DIR",
                         help="Explain an existing generated project")
    explain.add_argument("--preset", default=None, metavar="PRESET",
                         help="Preset to explain")
    explain.add_argument("--brick", action="append", default=[], metavar="BRICK",
                         help="Brick to include (repeatable)")
    explain.add_argument("--answers", default=None, metavar="FILE",
                         help="Answers file (.yaml/.json/.toml)")
    explain.add_argument("--set", dest="set_values", action="append", default=[],
                         metavar="KEY=VALUE", help="Set a variable (repeatable)")
    explain.add_argument("--all", action="store_true",
                         help="Show the full brick registry graph")
    explain.add_argument("--format", dest="format",
                         choices=["ascii", "mermaid", "json"], default="ascii",
                         help="Output format (ascii, mermaid, json)")

    schema = add("schema", allow_plugins=True,
                 help="Export JSON Schema / CLI contract for GUIs and AI agents")
    schema.add_argument(
        "target", nargs="?", default="all",
        choices=["all", "cli", "manifest", "lockfile", "brick", "answers", "config", "catalog"],
        help="Contract target to export (default: all)",
    )
    schema.add_argument("--out", default=None, metavar="FILE",
                        help="Write UTF-8 LF JSON schema to FILE")

    for command, help_text in (
        ("plan", "Show what create would write, without writing"),
        ("diff", "Unified diff of the plan against existing files"),
    ):
        child = add(command, allow_plugins=True, help=help_text)
        child.add_argument("name", nargs="?", help="Project name")
        _add_selection_flags(child, create=False)

    validate = add("validate", allow_plugins=True,
                   help="Validate builtin bricks, a brick, or a project")
    validate.add_argument(
        "path", nargs="?", default=None,
        help="Brick dir (brick.toml) or project dir; omit for all builtin bricks",
    )
    validate.add_argument(
        "--allow-modified",
        action="store_true",
        help="Warn instead of failing on modified managed files (missing/escaped still fail)",
    )

    doctor = add("doctor", allow_plugins=True, help="Check the local toolchain")
    doctor.add_argument("project_path", nargs="?", default=None, metavar="DIR",
                        help="Also check this generated project")
    doctor.add_argument("--project", default=None, metavar="DIR",
                        help="Also check this generated project")

    config = add("config", help="User config: author, license, default_preset, brick_paths")
    config.add_argument("action", nargs="?", default="list",
                        help="list (default), get, or set")
    config.add_argument("key", nargs="?", default=None, help="Config key")
    config.add_argument("value", nargs="*", default=[], help="Value for set")

    add("version", help="Print the version")
    add("help", help="Show this help")
    return parser


_HANDLERS: dict[str, Callable[[argparse.Namespace], int]] = {
    "create": _cmd_create,
    "init": _cmd_create,
    "new": _cmd_create,
    "add": _cmd_add,
    "list": _cmd_list,
    "ls": _cmd_list,
    "info": _cmd_info,
    "plan": _cmd_plan,
    "diff": _cmd_diff,
    "explain": _cmd_explain,
    "graph": _cmd_explain,
    "schema": _cmd_schema,
    "validate": _cmd_validate,
    "doctor": _cmd_doctor,
    "config": _cmd_config,
    "version": _cmd_version,
}


def _error_message(exc: BaseException) -> str:
    message = str(exc) or exc.__class__.__name__
    errors = getattr(exc, "errors", None)
    if isinstance(errors, (list, tuple)) and len(errors) > 1:
        details = [str(error) for error in errors if str(error) != message]
        if details:
            message += "\n" + "\n".join(f"  - {detail}" for detail in details)
    return message


def main(argv: list[str] | None = None) -> int:
    """Run the v3 CLI; returns a process exit code.

    ``--version``/``--help`` raise ``SystemExit(0)`` via argparse, matching
    the v2 CLI behaviour the legacy tests rely on.
    """
    args_list = list(sys.argv[1:] if argv is None else argv)
    json_hint = "--json" in args_list
    if json_hint and ("--version" in args_list or "-V" in args_list):
        emit({"name": "root-bricks", "version": __version__}, "", True)
        return 0
    parser = build_parser(json_mode=json_hint)
    try:
        args = parser.parse_args(args_list)
    except SystemExit as exc:
        if exc.code == 0:
            raise
        return int(exc.code) if isinstance(exc.code, int) else 2
    handler = _HANDLERS.get(args.command or "")
    if handler is None:  # no command, or explicit `help`
        emit(
            {"name": "root-bricks", "version": __version__, "help": HELP},
            HELP.rstrip("\n"),
            _json_mode(args),
        )
        return 0
    try:
        return handler(args)
    except KeyboardInterrupt:
        return emit_error("cancelled", 130, _json_mode(args))
    except EOFError:
        return emit_error(
            "interactive input required but stdin is closed; "
            "pass --yes with --preset/--brick for non-interactive use",
            2,
            _json_mode(args),
        )
    except BrokenPipeError:
        return 1
    except Exception as exc:  # top-level CLI boundary: no tracebacks for users
        if os.environ.get("ROOT_BRICKS_DEBUG"):
            raise
        exit_code = getattr(exc, "exit_code", 1)
        if not isinstance(exit_code, int) or exit_code == 0:
            exit_code = 1
        return emit_error(_error_message(exc), exit_code, _json_mode(args))
