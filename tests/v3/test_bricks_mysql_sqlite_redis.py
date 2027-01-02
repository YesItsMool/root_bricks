"""MySQL + SQLite + Redis bricks: composition, wiring, generated apps.

SQLite is run for real (file persistence across repository instances and
process restarts). MySQL/Redis have no server on this VM, so their wiring
is verified by rendered env/compose/CI content, Django settings parsing
and a fake Redis client in the generated FastAPI suite; CI service
containers exercise the live servers.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from root_bricks.api import create_project, list_bricks, plan_project
from root_bricks.cli import main
from root_bricks.core.model import ProjectSpec
from root_bricks.errors import ConflictError

VARIABLES = {"author": "Brick Test", "description": "DB demo"}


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


def _contents(preset: str) -> dict[str, str]:
    plan = plan_project(_spec(preset=preset))
    return {a.path: a.content.decode("utf-8") for a in plan.actions}


def test_new_brick_metadata() -> None:
    bricks = {b.name: b for b in list_bricks()}
    for name in ("mysql", "sqlite"):
        brick = bricks[name]
        assert brick.category == "database"
        assert brick.exclusive == ("primary-database",)
        assert "primary-database" in brick.provides
        assert "base" in brick.requires
    mysql_vars = {v.name: v for v in bricks["mysql"].variables}
    assert mysql_vars["database_url"].default == (
        "mysql://app:app@localhost:3306/{package_name}"
    )
    sqlite_vars = {v.name: v for v in bricks["sqlite"].variables}
    assert sqlite_vars["database_url"].default == "sqlite:///./data/app.db"
    redis = bricks["redis"]
    assert redis.exclusive == ("cache",)
    assert "cache" in redis.provides
    redis_vars = {v.name: v for v in redis.variables}
    assert redis_vars["redis_url"].default == "redis://localhost:6379/0"
    assert redis_vars["redis_cache_ttl"].default == 60


@pytest.mark.parametrize(
    "pair",
    [
        ("mysql", "postgres"),
        ("mysql", "sqlite"),
        ("mysql", "mongodb"),
        ("sqlite", "postgres"),
        ("sqlite", "mongodb"),
    ],
)
def test_primary_databases_are_mutually_exclusive(
    pair: tuple[str, str],
) -> None:
    with pytest.raises(ConflictError):
        plan_project(_spec(bricks=pair))


def test_redis_combines_with_a_primary_database() -> None:
    plan = plan_project(_spec(bricks=("fastapi", "sqlite", "redis")))
    assert plan.context["database_url"] == "sqlite:///./data/app.db"
    assert plan.context["redis_url"] == "redis://localhost:6379/0"
    plan = plan_project(_spec(bricks=("django", "mysql", "redis")))
    assert plan.context["database_url"].startswith("mysql://")
    assert plan.context["redis_cache_ttl"] == 60


def test_django_react_mysql_wiring() -> None:
    contents = _contents("django-react-mysql")
    assert "db/mysql/init.sql" in contents
    assert "name_lower" in contents["db/mysql/init.sql"]
    assert "INSERT IGNORE INTO items" in contents["db/mysql/init.sql"]
    assert "DATABASE_URL=mysql://app:app@localhost:3306/demo_app" in (
        contents[".env.example"]
    )
    compose = yaml.safe_load(contents["docker-compose.yml"])
    mysql = compose["services"]["mysql"]
    assert mysql["image"] == "mysql:8.4"
    assert "healthcheck" in mysql
    assert "mysql_data:/var/lib/mysql" in mysql["volumes"]
    backend = compose["services"]["backend"]
    assert backend["environment"]["DATABASE_URL"] == (
        "${COMPOSE_DATABASE_URL:-mysql://app:app@mysql:3306/demo_app}"
    )
    assert backend["depends_on"]["mysql"]["condition"] == "service_healthy"
    assert "mysql_data" in compose["volumes"]
    # Django really parses mysql:// and ships the driver.
    settings = contents["backend/config/settings.py"]
    assert "django.db.backends.mysql" in settings
    assert "pymysql.install_as_MySQLdb()" in settings
    assert "utf8mb4" in settings
    assert "pymysql" in contents["backend/requirements.txt"]
    # CI runs Django tests against a real MySQL service.
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    assert ci["jobs"]["backend"]["services"]["mysql"]["image"] == "mysql:8.4"
    assert "MySQL" in contents["README.md"]
    assert "db/mysql/" in contents["README.md"]


def test_fastapi_sqlite_redis_wiring() -> None:
    contents = _contents("fastapi-sqlite-redis")
    assert "backend/app/repositories/sqlite_items.py" in contents
    assert "backend/app/core/cache.py" in contents
    assert "backend/tests/test_sqlite_repository.py" in contents
    assert "backend/tests/test_cache.py" in contents
    assert "db/sqlite/init.sql" in contents
    assert "db/redis/README.md" in contents
    assert "DATABASE_URL=sqlite:///./data/app.db" in contents[".env.example"]
    assert "REDIS_URL=redis://localhost:6379/0" in contents[".env.example"]
    assert "REDIS_CACHE_TTL=60" in contents[".env.example"]
    assert "backend/data/" in contents[".gitignore"]
    compose = yaml.safe_load(contents["docker-compose.yml"])
    redis = compose["services"]["redis"]
    assert redis["image"] == "redis:7-alpine"
    assert redis["command"] == ["redis-server", "--appendonly", "yes"]
    assert "redis_data:/data" in redis["volumes"]
    assert "healthcheck" in redis
    backend = compose["services"]["backend"]
    assert backend["environment"]["REDIS_URL"] == (
        "${COMPOSE_REDIS_URL:-redis://redis:6379/0}"
    )
    assert backend["environment"]["DATABASE_URL"] == (
        "${DATABASE_URL:-sqlite:///./data/app.db}"
    )
    assert backend["depends_on"]["redis"]["condition"] == "service_healthy"
    assert "sqlite_data:/app/data" in backend["volumes"]
    assert "redis_data" in compose["volumes"]
    assert "sqlite_data" in compose["volumes"]
    # Cache-aside is wired into the service, with invalidation.
    service = contents["backend/app/services/items.py"]
    assert "get_list" in service and "set_list" in service
    assert service.count("invalidate()") >= 3
    assert "redis>=5.0" in contents["backend/requirements.txt"]
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    assert ci["jobs"]["backend"]["services"]["redis"]["image"] == (
        "redis:7-alpine"
    )


def test_django_sqlite_wiring() -> None:
    contents = _contents("django-sqlite")
    assert "DATABASE_URL=sqlite:///./data/app.db" in contents[".env.example"]
    assert "backend/data/" in contents[".gitignore"]
    compose = yaml.safe_load(contents["docker-compose.yml"])
    backend = compose["services"]["backend"]
    assert backend["environment"]["DATABASE_URL"] == (
        "${DATABASE_URL:-sqlite:///./data/app.db}"
    )
    assert "sqlite_data:/app/data" in backend["volumes"]
    assert "depends_on" not in backend  # no DB server to wait for
    settings = contents["backend/config/settings.py"]
    assert "mkdir(parents=True, exist_ok=True)" in settings


def test_other_backends_get_env_and_driver_wiring() -> None:
    # Flask + MySQL/Redis, Express + MySQL/Redis, NestJS + Redis compose
    # without presets; env + driver dependency must be real.
    plan = plan_project(_spec(bricks=("flask", "mysql", "redis")))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "database_url" in contents["backend/app/config.py"]
    assert "redis_url" in contents["backend/app/config.py"]
    assert "pymysql" in contents["backend/requirements.txt"]
    assert "redis>=5.0" in contents["backend/requirements.txt"]

    plan = plan_project(_spec(bricks=("express", "mysql", "redis")))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "databaseUrl" in contents["backend/src/config.js"]
    assert "redisUrl" in contents["backend/src/config.js"]
    package = json.loads(contents["backend/package.json"])
    assert "mysql2" in package["dependencies"]
    assert "redis" in package["dependencies"]

    plan = plan_project(_spec(bricks=("nestjs", "redis")))
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    assert "redisUrl" in contents["backend/src/config/configuration.ts"]
    package = json.loads(contents["backend/package.json"])
    assert "redis" in package["dependencies"]


def test_cli_create_and_validate_new_presets(
    tmp_path: Path, capsys: pytest.CaptureFixture
) -> None:
    for preset in (
        "django-react-mysql",
        "fastapi-sqlite-redis",
        "django-sqlite",
    ):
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
        assert json.loads(capsys.readouterr().out)
        assert main(["validate", str(out / "shop-app")]) == 0
        capsys.readouterr()
    assert main(["info", "redis", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)
    capsys.readouterr()


def test_generated_fastapi_sqlite_redis_tests_pass(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    target = tmp_path / "demo-app"
    create_project(_spec("fastapi-sqlite-redis", target=target),
                   run_hooks=False)
    env = {**os.environ, "REDIS_URL": ""}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests"],
        cwd=target / "backend",
        capture_output=True,
        text=True,
        timeout=300,
        env=env,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    # 16 base + 4 sqlite repository + 3 cache tests.
    assert "23 passed" in proc.stdout


def test_generated_fastapi_sqlite_persists_across_processes(
    tmp_path: Path,
) -> None:
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    target = tmp_path / "demo-app"
    create_project(_spec("fastapi-sqlite-redis", target=target),
                   run_hooks=False)
    backend = target / "backend"
    env = {
        **os.environ,
        "DATABASE_URL": "sqlite:///./data/app.db",
        # Unreachable Redis: the app must still boot (memory fallback).
        "REDIS_URL": "redis://127.0.0.1:6399/0",
    }
    create = (
        "from fastapi.testclient import TestClient\n"
        "from app.main import create_app\n"
        "with TestClient(create_app()) as c:\n"
        "    r = c.post('/api/items', json={'name': 'Persisted',"
        " 'quantity': 42})\n"
        "    assert r.status_code == 201, r.text\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", create],
        cwd=backend, capture_output=True, text=True, timeout=120, env=env,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (backend / "data" / "app.db").is_file()
    # A fresh process on the same file = a restart.
    check = (
        "from fastapi.testclient import TestClient\n"
        "from app.main import create_app\n"
        "with TestClient(create_app()) as c:\n"
        "    items = c.get('/api/items').json()\n"
        "    assert len(items) == 3, items\n"
        "    assert any(i['name'] == 'Persisted' and i['quantity'] == 42"
        " for i in items), items\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", check],
        cwd=backend, capture_output=True, text=True, timeout=120, env=env,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_generated_django_sqlite_migrate_seed_and_tests(
    tmp_path: Path,
) -> None:
    pytest.importorskip("django")
    target = tmp_path / "demo-app"
    create_project(_spec("django-sqlite", target=target), run_hooks=False)
    backend = target / "backend"
    env = {**os.environ, "DATABASE_URL": "sqlite:///./data/app.db"}
    for args in (["migrate", "--noinput"], ["seed_demo"], ["test"]):
        proc = subprocess.run(
            [sys.executable, "manage.py", *args],
            cwd=backend,
            capture_output=True,
            text=True,
            timeout=300,
            env=env,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
    assert (backend / "data" / "app.db").is_file()


def test_generated_django_mysql_settings_parse(tmp_path: Path) -> None:
    pytest.importorskip("django")
    pytest.importorskip("pymysql")
    target = tmp_path / "demo-app"
    create_project(_spec("django-react-mysql", target=target),
                   run_hooks=False)
    backend = target / "backend"
    env = {
        **os.environ,
        "DATABASE_URL": "mysql://app:app@127.0.0.1:3306/demo_app",
    }
    code = (
        "import os, django\n"
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')\n"
        "django.setup()\n"
        "from django.conf import settings\n"
        "db = settings.DATABASES['default']\n"
        "assert db['ENGINE'] == 'django.db.backends.mysql', db\n"
        "assert db['NAME'] == 'demo_app' and db['PORT'] == '3306', db\n"
        "assert db['OPTIONS']['charset'] == 'utf8mb4', db\n"
        "print('mysql settings OK')\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=backend, capture_output=True, text=True, timeout=120, env=env,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "mysql settings OK" in proc.stdout


def test_sqlite_init_sql_applies_and_seeds(tmp_path: Path) -> None:
    import sqlite3

    contents = _contents("fastapi-sqlite-redis")
    conn = sqlite3.connect(tmp_path / "app.db")
    conn.executescript(contents["db/sqlite/init.sql"])
    # Idempotent: second run neither errors nor duplicates seeds.
    conn.executescript(contents["db/sqlite/init.sql"])
    rows = conn.execute(
        "SELECT name, quantity FROM items ORDER BY id"
    ).fetchall()
    assert rows == [("Welcome item", 1), ("Second item", 5)]
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO items (name) VALUES ('welcome ITEM')"
        )
    conn.close()


def test_generated_javascript_syntax_with_mysql_redis(
    tmp_path: Path,
) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available")
    target = tmp_path / "demo-app"
    create_project(
        _spec(bricks=("express", "mysql", "redis"), target=target),
        run_hooks=False,
    )
    checked = 0
    for js in target.rglob("*.js"):
        if "node_modules" in js.parts:
            continue
        proc = subprocess.run(
            [node, "--check", str(js)],
            capture_output=True, text=True, timeout=60,
        )
        assert proc.returncode == 0, f"{js}: {proc.stderr}"
        checked += 1
    assert checked >= 5
