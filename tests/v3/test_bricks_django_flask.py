"""Django + Flask bricks: composition, wiring and generated-app execution.

Generated-app tests are importorskip-gated like the FastAPI one: they run
when django/flask are installed in the test environment and skip cleanly
otherwise (CI for generated projects installs the real dependencies).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from root_bricks.api import create_project, list_bricks, plan_project
from root_bricks.cli import main
from root_bricks.core.model import ProjectSpec
from root_bricks.errors import ConflictError

VARIABLES = {"author": "Brick Test", "description": "Django/Flask demo"}


def _spec(
    preset: str | None = None,
    bricks: tuple[str, ...] = (),
    target: Path | None = None,
) -> ProjectSpec:
    return ProjectSpec(
        name="demo-app",
        preset=preset,
        bricks=bricks,
        variables=dict(VARIABLES),
        target_dir=target,
    )


def test_django_and_flask_are_backend_bricks() -> None:
    bricks = {b.name: b for b in list_bricks()}
    for name, port in (("django", 8000), ("flask", 5000)):
        brick = bricks[name]
        assert brick.category == "backend"
        assert brick.exclusive == ("backend",)
        assert "base" in brick.requires
        variables = {v.name: v for v in brick.variables}
        assert variables["backend_port"].default == port
        assert variables["python_version"].default == "3.12"


@pytest.mark.parametrize(
    ("preset", "port", "markers"),
    [
        (
            "django-api",
            8000,
            [
                "backend/manage.py",
                "backend/config/settings.py",
                "backend/config/middleware.py",
                "backend/items/models.py",
                "backend/items/migrations/0001_initial.py",
                "backend/items/services.py",
                "backend/tests/test_items.py",
            ],
        ),
        (
            "django-react-postgres",
            8000,
            ["backend/manage.py", "frontend/src/App.jsx", "db/postgres/init.sql"],
        ),
        (
            "flask-api",
            5000,
            [
                "backend/wsgi.py",
                "backend/app/__init__.py",
                "backend/app/routes/items.py",
                "backend/app/services/items.py",
                "backend/app/repositories/items.py",
                "backend/tests/test_items.py",
            ],
        ),
        ("flask-react", 5000, ["backend/wsgi.py", "frontend/src/App.jsx"]),
    ],
)
def test_new_preset_plan_wiring(
    preset: str, port: int, markers: list[str]
) -> None:
    plan = plan_project(_spec(preset=preset))
    paths = {a.path for a in plan.actions}
    for marker in markers:
        assert marker in paths, marker
    assert plan.context["backend_port"] == port
    assert plan.context["api_base_url"] == f"http://localhost:{port}"
    assert plan.context["cors_origins"] == "http://localhost:5173"
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    # Docker + CI + testing layers know about the new backends.
    assert "backend:" in contents["docker-compose.yml"]
    assert "/api/health" in contents["docker-compose.yml"]
    assert "gunicorn" in contents["backend/Dockerfile"]
    assert "Backend (" in contents[".github/workflows/ci.yml"]
    assert "BACKEND_PORT" in contents[".env.example"]
    assert "CORS_ORIGINS" in contents[".env.example"]


def test_django_preset_wires_postgres_and_secret_env() -> None:
    plan = plan_project(_spec(preset="django-api"))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "DJANGO_SECRET_KEY" in contents[".env.example"]
    assert "DJANGO_SECRET_KEY" in contents["docker-compose.yml"]
    assert "psycopg" in contents["backend/requirements.txt"]
    assert "DATABASE_URL" in contents["backend/config/settings.py"]
    assert "seed_demo" in contents["backend/Dockerfile"]
    assert "manage.py test" in contents[".github/workflows/ci.yml"]
    assert "manage.py test" in contents["Makefile"]


def test_flask_preset_has_no_database_dependency() -> None:
    plan = plan_project(_spec(preset="flask-api"))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "flask-cors" in contents["backend/requirements.txt"]
    assert "psycopg" not in contents["backend/requirements.txt"]
    assert "pytest" in contents[".github/workflows/ci.yml"]


@pytest.mark.parametrize("pair", [("django", "fastapi"), ("flask", "express"),
                                  ("django", "flask")])
def test_two_backends_conflict(pair: tuple[str, str]) -> None:
    with pytest.raises(ConflictError):
        plan_project(_spec(bricks=pair))


def test_django_without_postgres_uses_sqlite_default() -> None:
    plan = plan_project(_spec(bricks=("django",)))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "psycopg" not in contents["backend/requirements.txt"]
    assert "sqlite" in contents["backend/config/settings.py"].lower()


def test_cli_create_and_validate_new_presets(
    tmp_path: Path, capsys: pytest.CaptureFixture
) -> None:
    for preset in ("django-api", "flask-api"):
        out = tmp_path / preset
        code = main(
            [
                "create",
                "shop-app",
                "--preset",
                preset,
                "--yes",
                "--no-hooks",
                "-o",
                str(out),
                "--json",
            ]
        )
        assert code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload
        assert (out / "shop-app" / "backend").is_dir()
        assert main(["validate", str(out / "shop-app")]) == 0
        capsys.readouterr()
    assert main(["info", "django", "--json"]) == 0
    info = json.loads(capsys.readouterr().out)
    assert info
    capsys.readouterr()


def test_generated_django_app_tests_pass(tmp_path: Path) -> None:
    pytest.importorskip("django")
    target = tmp_path / "demo-app"
    create_project(_spec(preset="django-api", target=target), run_hooks=False)
    proc = subprocess.run(
        [sys.executable, "manage.py", "test", "-v", "0"],
        cwd=target / "backend",
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "OK" in proc.stderr + proc.stdout


def test_generated_flask_app_tests_pass(tmp_path: Path) -> None:
    pytest.importorskip("flask")
    pytest.importorskip("flask_cors")
    target = tmp_path / "demo-app"
    create_project(_spec(preset="flask-api", target=target), run_hooks=False)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests"],
        cwd=target / "backend",
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "passed" in proc.stdout
