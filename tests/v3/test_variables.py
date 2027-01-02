"""Variable merge/derivation tests."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from root_bricks.core.graph import resolve
from root_bricks.core.model import Preset, ProjectSpec
from root_bricks.core.variables import build_context, resolve_variables
from root_bricks.errors import ValidationError
from root_bricks.registry import Registry


def _bricks(registry: Registry, *names: str):  # type: ignore[no-untyped-def]
    return resolve(list(names), registry).bricks


def test_derived_variables(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "fastapi", "react-vite", "postgres")
    resolved = resolve_variables(bricks, project_name="My Cool App!")
    ctx = resolved.context
    assert ctx["project_slug"] == "my-cool-app"
    assert ctx["package_name"] == "my_cool_app"
    assert ctx["api_base_url"] == "http://localhost:8000"
    assert ctx["cors_origins"] == "http://localhost:5173"
    # {project_slug} placeholder in the postgres default is interpolated.
    assert ctx["database_url"].endswith("/my-cool-app")
    assert ctx["bricks"] == frozenset({"base", "fastapi", "react-vite", "postgres"})
    assert ctx["preset"] is None
    assert "backend" in ctx["brick_categories"]
    assert ctx["root_bricks_version"]


def test_package_name_valid_identifier(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "base")
    resolved = resolve_variables(bricks, project_name="3D Printer")
    assert resolved.context["package_name"] == "app_3d_printer"


def test_merge_order(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "fastapi")
    preset = Preset(
        name="p", description="d", bricks=(), variables={"backend_port": 7000}
    )
    # brick default 8000 < config < preset 7000 < answers < user
    resolved = resolve_variables(
        bricks,
        project_name="x",
        preset=preset,
        config_defaults={"backend_port": 6000, "author": "Config Author"},
        answers={"backend_port": 9000},
        user_variables={"backend_port": "9100"},
    )
    assert resolved.context["backend_port"] == 9100
    assert resolved.context["author"] == "Config Author"
    assert resolved.context["api_base_url"] == "http://localhost:9100"

    resolved = resolve_variables(
        bricks, project_name="x", preset=preset, answers={"backend_port": 9000}
    )
    assert resolved.context["backend_port"] == 9000

    resolved = resolve_variables(bricks, project_name="x", preset=preset)
    assert resolved.context["backend_port"] == 7000


def test_user_can_override_derived(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "fastapi")
    resolved = resolve_variables(
        bricks,
        project_name="x",
        user_variables={"api_base_url": "https://api.example.com"},
    )
    assert resolved.context["api_base_url"] == "https://api.example.com"


def test_user_value_not_placeholder_interpolated(
    standard_registry: Registry,
) -> None:
    bricks = _bricks(standard_registry, "postgres")
    resolved = resolve_variables(
        bricks,
        project_name="My App",
        user_variables={"database_url": "postgresql://h/{project_slug}"},
    )
    assert resolved.context["database_url"] == "postgresql://h/{project_slug}"


def test_conflicting_defaults_first_wins_with_note(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick(
        "one",
        variables=[{"name": "backend_port", "type": "int", "default": 8000}],
    )
    make_brick(
        "two",
        variables=[{"name": "backend_port", "type": "int", "default": 5000}],
    )
    registry = make_registry()
    resolved = resolve_variables(_bricks(registry, "one", "two"), project_name="x")
    assert resolved.context["backend_port"] == 8000
    assert any("first definition wins" in note for note in resolved.notes)


def test_conflicting_types_rejected(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick("one", variables=[{"name": "port", "type": "int", "default": 1}])
    make_brick("two", variables=[{"name": "port", "type": "str", "default": "x"}])
    registry = make_registry()
    with pytest.raises(ValidationError, match="conflicting types"):
        resolve_variables(_bricks(registry, "one", "two"), project_name="x")


def test_required_variable_missing(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick(
        "needy",
        variables=[{"name": "api_key", "type": "str", "required": True}],
    )
    registry = make_registry()
    with pytest.raises(ValidationError, match="api_key.*required"):
        resolve_variables(_bricks(registry, "needy"), project_name="x")
    resolved = resolve_variables(
        _bricks(registry, "needy"),
        project_name="x",
        user_variables={"api_key": "secret"},
    )
    assert resolved.context["api_key"] == "secret"


def test_all_validation_errors_collected(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "fastapi")
    with pytest.raises(ValidationError) as excinfo:
        resolve_variables(
            bricks,
            project_name="x",
            user_variables={"backend_port": 99999, "license": "BSD"},
        )
    assert len(excinfo.value.errors) == 2


def test_unknown_user_variable_passes_through(
    standard_registry: Registry,
) -> None:
    bricks = _bricks(standard_registry, "base")
    resolved = resolve_variables(
        bricks, project_name="x", user_variables={"custom_flag": "on"}
    )
    assert resolved.context["custom_flag"] == "on"


def test_secret_names_tracked(standard_registry: Registry) -> None:
    bricks = _bricks(standard_registry, "postgres")
    resolved = resolve_variables(bricks, project_name="x")
    assert resolved.secret_names == frozenset({"database_url"})


def test_build_context_from_spec(standard_registry: Registry) -> None:
    spec = ProjectSpec(
        name="Demo",
        bricks=("express",),
        variables={"backend_port": 5001},
        defaults={"author": "Mulchand"},
    )
    resolved = build_context(spec, _bricks(standard_registry, "express"))
    assert resolved.context["project_name"] == "Demo"
    assert resolved.context["author"] == "Mulchand"
    assert resolved.context["api_base_url"] == "http://localhost:5001"


def test_capabilities_populated_and_excluded_from_manifest_and_explain() -> None:
    from root_bricks.api import plan_project
    from root_bricks.core.explain import explain_selection
    from root_bricks.core.expressions import evaluate
    from root_bricks.core.manifest import build_manifest
    from root_bricks.core.variables import INTERNAL_CONTEXT_KEYS

    real_registry = Registry()
    assert "capabilities" in INTERNAL_CONTEXT_KEYS
    bricks = _bricks(real_registry, "fastapi", "react-vite", "postgres")
    resolved = resolve_variables(bricks, project_name="CapApp")
    caps = resolved.context["capabilities"]
    assert isinstance(caps, frozenset)
    assert {"backend", "frontend", "primary-database", "sql", "vite"}.issubset(caps)

    assert evaluate("'sql' in capabilities", resolved.context) is True
    assert evaluate("'vite' in capabilities", resolved.context) is True
    assert evaluate("'sqlite' not in capabilities", resolved.context) is True
    assert evaluate("'mongodb' in capabilities", resolved.context) is False

    spec = ProjectSpec(name="CapApp", bricks=("fastapi", "react-vite", "postgres"))
    plan = plan_project(spec, real_registry)
    manifest = build_manifest(plan)
    assert "capabilities" not in manifest["variables"]

    report = explain_selection(spec, real_registry)
    assert "capabilities" not in report.variables


def test_derived_urls_scoped_to_port_variables() -> None:
    real_registry = Registry()

    ml_bricks = resolve(["base", "ml", "pytorch", "mlops"], real_registry).bricks
    ml_resolved = resolve_variables(ml_bricks, project_name="MLOnly")
    assert "api_base_url" not in ml_resolved.context
    assert "cors_origins" not in ml_resolved.context
    assert ml_resolved.context["project_slug"] == "ml-only"
    assert ml_resolved.context["package_name"] == "ml_only"

    base_resolved = resolve_variables(
        resolve(["base"], real_registry).bricks, project_name="BaseOnly"
    )
    assert "api_base_url" not in base_resolved.context
    assert "cors_origins" not in base_resolved.context

    fe_resolved = resolve_variables(
        resolve(["base", "react-vite"], real_registry).bricks, project_name="FeOnly"
    )
    assert "api_base_url" not in fe_resolved.context
    assert fe_resolved.context["cors_origins"] == "http://localhost:5173"

    be_resolved = resolve_variables(
        resolve(["base", "fastapi"], real_registry).bricks, project_name="BeOnly"
    )
    assert be_resolved.context["api_base_url"] == "http://localhost:8000"
    assert be_resolved.context["cors_origins"] == "http://localhost:5173"


def test_real_registry_capabilities_for_sql_and_vite() -> None:
    real_registry = Registry()
    for db in ("postgres", "mysql", "sqlite"):
        resolved = resolve_variables(
            resolve([db], real_registry).bricks, project_name="DbApp"
        )
        assert "sql" in resolved.context["capabilities"]
        assert "primary-database" in resolved.context["capabilities"]

    for fe in ("react-vite", "vue"):
        resolved = resolve_variables(
            resolve([fe], real_registry).bricks, project_name="FeApp"
        )
        assert "vite" in resolved.context["capabilities"]
        assert "frontend" in resolved.context["capabilities"]

    next_resolved = resolve_variables(
        resolve(["nextjs"], real_registry).bricks, project_name="NextApp"
    )
    assert "frontend" in next_resolved.context["capabilities"]
    assert "vite" not in next_resolved.context["capabilities"]
