"""Persistence wiring: Express + Mongoose repository.

Express + MongoDB now persists through a Mongoose model/repository
instead of the in-memory seam; without the mongodb brick the memory
repository (same async surface) stays. No MongoDB server exists on
this VM, so generated item tests skip without MONGODB_URI_TEST and
generated CI runs them against a real MongoDB service container.
"""

from __future__ import annotations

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


def test_mern_persists_via_mongoose() -> None:
    contents = _contents(preset="mern")
    assert "backend/src/repositories/mongoose-items.js" in contents
    assert "backend/src/repositories/memory-items.js" not in contents
    assert "backend/tests/mongoose-repository.test.js" in contents

    model = contents["backend/src/models/item.js"]
    assert "items_name_unique_idx" in model
    assert "collation" in model
    assert "maxlength: 120" in model

    repo = contents["backend/src/repositories/mongoose-items.js"]
    assert "DuplicateItemNameError" in repo
    assert "11000" in repo  # duplicate-key race -> 409, not 500
    assert "seedItemsIfEmpty" in repo

    service = contents["backend/src/services/items.js"]
    assert "repositories/mongoose-items.js" in service
    assert "export async function createItem" in service

    routes = contents["backend/src/routes/items.js"]
    assert "await createItem" in routes
    assert "[0-9a-fA-F]{24}" in routes  # ObjectId-shaped ids

    index = contents["backend/src/index.js"]
    assert "await connectMongo()" in index
    assert "await seedItemsIfEmpty()" in index

    mongo = contents["backend/src/db/mongo.js"]
    assert "Item.init()" in mongo

    readme = contents["backend/README.md"]
    assert "persist in MongoDB" in readme
    assert "in-memory today" not in readme

    # Generated tests need a real MongoDB and skip honestly without one;
    # generated CI provides it as a service container.
    items_test = contents["backend/tests/items.test.js"]
    assert "MONGODB_URI_TEST" in items_test
    assert "t.skip" in items_test
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["mongodb"]["image"] == "mongo:7"
    test_step = next(s for s in backend["steps"] if s.get("name") == "Test")
    assert test_step["env"]["MONGODB_URI_TEST"].startswith("mongodb://")


def test_express_api_preset_persists_via_mongoose() -> None:
    contents = _contents(preset="express-api")
    assert "backend/src/repositories/mongoose-items.js" in contents
    assert "backend/src/models/item.js" in contents


def test_express_without_mongodb_keeps_memory_repository() -> None:
    contents = _contents(bricks=("express",))
    assert "backend/src/repositories/memory-items.js" in contents
    assert "backend/src/repositories/mongoose-items.js" not in contents
    assert "backend/src/models/item.js" not in contents
    assert "backend/tests/mongoose-repository.test.js" not in contents
    service = contents["backend/src/services/items.js"]
    assert "repositories/memory-items.js" in service
    assert "export async function createItem" in service
    routes = contents["backend/src/routes/items.js"]
    assert "await createItem" in routes
    assert "[0-9a-fA-F]{24}" not in routes
    package = contents["backend/package.json"]
    assert "mongoose" not in package
