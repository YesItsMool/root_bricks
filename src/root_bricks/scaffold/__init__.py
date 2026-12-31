"""Scaffolding engine and built-in templates (root_bricks v2)."""

from .engine import (
    CreateResult,
    ScaffoldError,
    create_project,
    doctor,
    list_templates,
    load_config,
    load_custom_template,
    package_name,
    validate_project,
    validate_project_name,
)
from .templates import BUILTIN_TEMPLATES, LICENSES, Template

__all__ = [
    "BUILTIN_TEMPLATES",
    "LICENSES",
    "CreateResult",
    "ScaffoldError",
    "Template",
    "create_project",
    "doctor",
    "list_templates",
    "load_config",
    "load_custom_template",
    "package_name",
    "validate_project",
    "validate_project_name",
]
