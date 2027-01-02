"""Core engine for root_bricks v3.

Exports are loaded lazily (PEP 562) so importing legacy modules in this
package (``tech_stack``, ``project_generator``) never drags in the v3
engine, and submodule imports cannot deadlock on package initialisation.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .answers import AnswersDocument, load_answers, load_answers_document
    from .apply import ApplyResult, apply_plan
    from .expressions import evaluate
    from .graph import Resolution, resolve
    from .manifest import is_managed_file, read_lockfile, read_manifest
    from .model import Brick, ConditionalFile, Preset, ProjectSpec, Variable
    from .plan import FileAction, Plan, build_plan, render_diff
    from .variables import ResolvedVariables, build_context, resolve_variables

__all__ = [
    "AnswersDocument",
    "ApplyResult",
    "Brick",
    "ConditionalFile",
    "FileAction",
    "Plan",
    "Preset",
    "ProjectSpec",
    "Resolution",
    "ResolvedVariables",
    "Variable",
    "apply_plan",
    "build_context",
    "build_plan",
    "evaluate",
    "is_managed_file",
    "load_answers",
    "load_answers_document",
    "read_lockfile",
    "read_manifest",
    "render_diff",
    "resolve",
    "resolve_variables",
]

_EXPORTS: dict[str, str] = {
    "AnswersDocument": "answers",
    "load_answers": "answers",
    "load_answers_document": "answers",
    "ApplyResult": "apply",
    "apply_plan": "apply",
    "evaluate": "expressions",
    "Resolution": "graph",
    "resolve": "graph",
    "is_managed_file": "manifest",
    "read_lockfile": "manifest",
    "read_manifest": "manifest",
    "Brick": "model",
    "ConditionalFile": "model",
    "Preset": "model",
    "ProjectSpec": "model",
    "Variable": "model",
    "FileAction": "plan",
    "Plan": "plan",
    "build_plan": "plan",
    "render_diff": "plan",
    "ResolvedVariables": "variables",
    "build_context": "variables",
    "resolve_variables": "variables",
}


def __getattr__(name: str) -> Any:
    module_name = _EXPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from importlib import import_module

    module = import_module(f".{module_name}", __name__)
    return getattr(module, name)


def __dir__() -> list[str]:
    return sorted(__all__)
