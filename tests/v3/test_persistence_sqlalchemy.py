"""Persistence wiring: SQLAlchemy repositories for FastAPI + Flask.

FastAPI + PostgreSQL/MySQL and Flask + PostgreSQL/MySQL/SQLite now
persist through a sync SQLAlchemy repository selected by DATABASE_URL;
without a SQL database brick the in-memory repository stays, and
FastAPI + SQLite keeps its stdlib repository. No PostgreSQL/MySQL
server exists on this VM, so the repository SQL is run for real
against SQLite files (same code path, engine selected by URL) and
generated CI runs the suites against real database services.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from root_bricks.api import create_project, plan_project
from root_bricks.core.model import ProjectSpec

VARIABLES = {"author": "Persistence Test", "description": "DB demo"}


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


def _contents(
    preset: str | None = None, bricks: tuple[str, ...] = ()
) -> dict[str, str]:
    plan = plan_project(_spec(preset=preset, bricks=bricks))
    return {a.path: a.content.decode("utf-8") for a in plan.actions}


def test_fastapi_postgres_persists_via_sqlalchemy() -> None:
    contents = _contents(preset="fastapi-react-postgres")
    repo = contents["backend/app/repositories/sqlalchemy_items.py"]
    assert "class SQLAlchemyItemRepository" in repo
    assert "postgresql+psycopg://" in repo
    assert "backend/tests/test_sqlalchemy_repository.py" in contents
    service = contents["backend/app/services/items.py"]
    assert "from app.repositories.sqlalchemy_items import" in service
    assert "DuplicateItemNameError" in service
    requirements = contents["backend/requirements.txt"]
    assert "sqlalchemy>=2.0" in requirements
    assert "psycopg[binary]>=3.1" in requirements
    assert "sqlalchemy>=2.0" in contents["backend/pyproject.toml"]
    # Tests isolate on a throwaway SQLite file unless CI provides a DB.
    conftest = contents["backend/tests/conftest.py"]
    assert "root-bricks-test-" in conftest
    assert "sqlalchemy_items import item_repository" in conftest
    # CI runs the suite against a real PostgreSQL service.
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["postgres"]["image"] == "postgres:16-alpine"
    test_step = next(
        s for s in backend["steps"] if s.get("name") == "Test"
    )
    assert test_step["env"]["DATABASE_URL"].startswith("postgresql://")
    assert "SQLAlchemy repository" in contents["backend/README.md"]
    assert "in-memory today" not in contents["backend/README.md"]


def test_fastapi_mysql_persists_via_sqlalchemy() -> None:
    contents = _contents(bricks=("fastapi", "mysql", "docker",
                                  "github-actions-ci", "testing"))
    assert "backend/app/repositories/sqlalchemy_items.py" in contents
    requirements = contents["backend/requirements.txt"]
    assert "sqlalchemy>=2.0" in requirements
    assert "pymysql>=1.1" in requirements
    assert "psycopg" not in requirements
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["mysql"]["image"] == "mysql:8.4"
    test_step = next(
        s for s in backend["steps"] if s.get("name") == "Test"
    )
    assert test_step["env"]["DATABASE_URL"].startswith("mysql://")


@pytest.mark.parametrize("db", ["postgres", "mysql", "sqlite"])
def test_flask_sql_databases_persist_via_sqlalchemy(db: str) -> None:
    contents = _contents(
        bricks=("flask", db, "docker", "github-actions-ci", "testing")
    )
    assert "backend/app/repositories/sqlalchemy_items.py" in contents
    assert "backend/tests/test_sqlalchemy_repository.py" in contents
    service = contents["backend/app/services/items.py"]
    assert "SQLAlchemyItemRepository" in service
    requirements = contents["backend/requirements.txt"]
    assert "sqlalchemy>=2.0" in requirements
    if db == "postgres":
        assert "psycopg[binary]>=3.1" in requirements
        ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
        assert "postgres" in ci["jobs"]["backend"]["services"]
    if db == "mysql":
        assert "pymysql>=1.1" in requirements
        ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
        assert "mysql" in ci["jobs"]["backend"]["services"]
    assert "persist" in contents["backend/README.md"].lower()


def test_no_database_brick_keeps_in_memory_repository() -> None:
    for bricks in (("fastapi",), ("flask",)):
        contents = _contents(bricks=bricks)
        assert (
            "backend/app/repositories/sqlalchemy_items.py" not in contents
        )
        assert "sqlalchemy" not in contents["backend/requirements.txt"]
        assert "InMemoryItemRepository" in contents[
            "backend/app/services/items.py"
        ]


def test_fastapi_sqlite_keeps_stdlib_repository() -> None:
    contents = _contents(preset="fastapi-sqlite-redis")
    assert "backend/app/repositories/sqlite_items.py" in contents
    assert "backend/app/repositories/sqlalchemy_items.py" not in contents
    assert "sqlalchemy" not in contents["backend/requirements.txt"]


def test_flask_sqlite_preset_wiring() -> None:
    contents = _contents(preset="flask-sqlite")
    assert "db/sqlite/init.sql" in contents
    assert "backend/app/repositories/sqlalchemy_items.py" in contents
    compose = yaml.safe_load(contents["docker-compose.yml"])
    backend = compose["services"]["backend"]
    assert backend["environment"]["DATABASE_URL"] == (
        "${DATABASE_URL:-sqlite:///./data/app.db}"
    )
    assert "sqlite_data:/app/data" in backend["volumes"]


def _run_generated_suite(backend: Path) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items()
           if k not in {"DATABASE_URL", "REDIS_URL"}}
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=backend, env=env, capture_output=True, text=True,
        timeout=300, check=False,
    )


@pytest.mark.parametrize(
    "preset", ["fastapi-react-postgres", "flask-sqlite"]
)
def test_generated_app_suite_passes(
    preset: str, tmp_path: Path
) -> None:
    pytest.importorskip("sqlalchemy")
    if preset.startswith("fastapi"):
        pytest.importorskip("fastapi")
        pytest.importorskip("httpx")
    elif preset.startswith("flask"):
        pytest.importorskip("flask")
        pytest.importorskip("flask_cors")
    target = tmp_path / "demo-app"
    create_project(_spec(preset=preset, target=target), run_hooks=False)
    result = _run_generated_suite(target / "backend")
    assert result.returncode == 0, result.stdout + result.stderr
    assert " passed" in result.stdout


def test_flask_sqlite_persistence_across_processes(
    tmp_path: Path,
) -> None:
    """Create in one process, read it back in a fresh process."""
    pytest.importorskip("flask")
    pytest.importorskip("flask_cors")
    pytest.importorskip("sqlalchemy")
    target = tmp_path / "demo-app"
    create_project(
        _spec(preset="flask-sqlite", target=target), run_hooks=False
    )
    backend = target / "backend"
    create = subprocess.run(
        [sys.executable, "-c",
         "from app import create_app\n"
         "c = create_app().test_client()\n"
         "r = c.post('/api/items', json={'name': 'RestartProof',"
         " 'quantity': 2})\n"
         "assert r.status_code == 201, r.get_data(as_text=True)\n"],
        cwd=backend, capture_output=True, text=True, timeout=120,
        check=False,
    )
    assert create.returncode == 0, create.stdout + create.stderr
    assert (backend / "data" / "app.db").exists()
    read = subprocess.run(
        [sys.executable, "-c",
         "from app import create_app\n"
         "c = create_app().test_client()\n"
         "names = [i['name'] for i in c.get('/api/items').get_json()]\n"
         "assert names == ['Welcome item', 'Second item',"
         " 'RestartProof'], names\n"],
        cwd=backend, capture_output=True, text=True, timeout=120,
        check=False,
    )
    assert read.returncode == 0, read.stdout + read.stderr
