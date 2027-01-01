"""Persistence wiring: Express + SQL repository (Postgres/MySQL/SQLite).

Express + a SQL database brick now persists through
``src/repositories/sql-items.js`` instead of the in-memory seam;
without a database brick the memory repository (same async surface)
stays. SQLite uses Node's built-in ``node:sqlite`` so generated tests
run with no server; PostgreSQL/MySQL generated tests skip without
``DATABASE_URL_TEST`` and generated CI provides service containers.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from root_bricks.api import plan_project
from root_bricks.core.model import ProjectSpec

VARIABLES = {"author": "Persistence Test", "description": "DB demo"}


def _contents(
    preset: str | None = None, bricks: tuple[str, ...] = ()
) -> dict[str, str]:
    spec = ProjectSpec(
        name="demo-app",
        preset=preset,
        bricks=bricks,
        variables=dict(VARIABLES),
        target_dir=Path("/tmp/unused"),
    )
    plan = plan_project(spec)
    return {a.path: a.content.decode("utf-8") for a in plan.actions}


def test_express_sqlite_persists_via_node_sqlite() -> None:
    contents = _contents(preset="express-sqlite")
    assert "backend/src/repositories/sql-items.js" in contents
    assert "backend/src/repositories/memory-items.js" not in contents
    assert "backend/tests/sql-repository.test.js" in contents

    repo = contents["backend/src/repositories/sql-items.js"]
    assert "node:sqlite" in repo
    assert "DuplicateItemNameError" in repo
    assert "seedItemsIfEmpty" in repo
    assert "lower(name)" in repo  # case-insensitive unique index

    service = contents["backend/src/services/items.js"]
    assert "repositories/sql-items.js" in service

    index = contents["backend/src/index.js"]
    assert "await connectSql()" in index
    assert "await seedItemsIfEmpty()" in index
    assert "await closeSql()" in index

    package = json.loads(contents["backend/package.json"])
    assert package["engines"]["node"] == ">=22.5.0"
    assert "pg" not in package["dependencies"]
    assert "mysql2" not in package["dependencies"]

    # SQLite tests need no server and must not touch the dev database.
    items_test = contents["backend/tests/items.test.js"]
    assert "DATABASE_URL" in items_test
    assert "mkdtempSync" in items_test
    assert "DATABASE_URL_TEST" not in items_test

    readme = contents["backend/README.md"]
    assert "persist" in readme
    assert "in-memory today" not in readme

    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    setup = next(
        s for s in backend["steps"] if s.get("uses", "").startswith("actions/setup-node")
    )
    assert setup["with"]["node-version"] == "22"


def test_express_postgres_persists_via_pg_with_ci_service() -> None:
    contents = _contents(preset="express-postgres")
    repo = contents["backend/src/repositories/sql-items.js"]
    assert 'from "pg"' in repo
    assert "23505" in repo  # unique_violation race -> 409, not 500
    assert "RETURNING id" in repo

    package = json.loads(contents["backend/package.json"])
    assert "pg" in package["dependencies"]

    items_test = contents["backend/tests/items.test.js"]
    assert "DATABASE_URL_TEST" in items_test
    assert "t.skip" in items_test

    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["postgres"]["image"] == "postgres:16-alpine"
    test_step = next(s for s in backend["steps"] if s.get("name") == "Test")
    assert test_step["env"]["DATABASE_URL_TEST"].startswith("postgresql://")


def test_express_mysql_persists_via_mysql2_with_ci_service() -> None:
    contents = _contents(bricks=("express", "mysql", "github-actions-ci"))
    repo = contents["backend/src/repositories/sql-items.js"]
    assert 'from "mysql2/promise"' in repo
    assert "ER_DUP_ENTRY" in repo
    assert "name_lower" in repo  # generated-column unique name

    package = json.loads(contents["backend/package.json"])
    assert "mysql2" in package["dependencies"]

    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["mysql"]["image"] == "mysql:8.4"
    test_step = next(s for s in backend["steps"] if s.get("name") == "Test")
    assert test_step["env"]["DATABASE_URL_TEST"].startswith("mysql://")


def test_express_without_database_keeps_memory_repository() -> None:
    contents = _contents(bricks=("express",))
    assert "backend/src/repositories/memory-items.js" in contents
    assert "backend/src/repositories/sql-items.js" not in contents
    assert "backend/tests/sql-repository.test.js" not in contents
    package = json.loads(contents["backend/package.json"])
    assert "pg" not in package["dependencies"]
