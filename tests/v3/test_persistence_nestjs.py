"""Persistence wiring: NestJS + Mongoose repository.

NestJS + MongoDB now persists through a Mongoose schema/repository
behind the abstract ItemsRepository surface; without the mongodb brick
the in-memory implementation (same async surface) stays. Generated
e2e tests skip without MONGODB_URI_TEST; generated CI provides a real
MongoDB service container.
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


def test_nestjs_mongodb_preset_persists_via_mongoose() -> None:
    contents = _contents(preset="nestjs-mongodb")
    assert "backend/src/items/mongoose-items.repository.ts" in contents
    assert "backend/src/items/item.schema.ts" in contents

    schema = contents["backend/src/items/item.schema.ts"]
    assert "items_name_unique_idx" in schema
    assert "collation" in schema
    assert "maxlength: 120" in schema

    repo = contents["backend/src/items/mongoose-items.repository.ts"]
    assert "DuplicateItemNameError" in repo
    assert "11000" in repo  # duplicate-key race -> 409, not 500
    assert "seedIfEmpty" in repo
    assert "OnModuleInit" in repo  # connect + index + seed on startup

    module = contents["backend/src/items/items.module.ts"]
    assert "useClass: MongooseItemsRepository" in module

    service = contents["backend/src/items/items.service.ts"]
    assert "async create" in service
    assert "DuplicateItemNameError" in service

    controller = contents["backend/src/items/items.controller.ts"]
    assert "ParseIntPipe" not in controller  # ObjectId string ids
    assert "id: string" in controller

    entity = contents["backend/src/items/entities/item.entity.ts"]
    assert "id: string" in entity

    readme = contents["backend/README.md"]
    assert "persist in MongoDB" in readme

    # Generated e2e needs a real MongoDB and skips honestly without one;
    # generated CI provides it as a service container.
    e2e = contents["backend/test/app.e2e-spec.ts"]
    assert "MONGODB_URI_TEST" in e2e
    assert "describe.skip" in e2e
    ci = yaml.safe_load(contents[".github/workflows/ci.yml"])
    backend = ci["jobs"]["backend"]
    assert backend["services"]["mongodb"]["image"] == "mongo:7"
    e2e_step = next(
        s for s in backend["steps"] if s.get("name") == "End-to-end tests"
    )
    assert e2e_step["env"]["MONGODB_URI_TEST"].startswith("mongodb://")


def test_nestjs_without_mongodb_keeps_memory_repository() -> None:
    contents = _contents(preset="nestjs-api")
    assert "backend/src/items/mongoose-items.repository.ts" not in contents
    assert "backend/src/items/item.schema.ts" not in contents
    module = contents["backend/src/items/items.module.ts"]
    assert "useClass: MemoryItemsRepository" in module
    controller = contents["backend/src/items/items.controller.ts"]
    assert "ParseIntPipe" in controller
    entity = contents["backend/src/items/entities/item.entity.ts"]
    assert "id: number" in entity
    package = contents["backend/package.json"]
    assert "mongoose" not in package
    readme = contents["backend/README.md"]
    assert "in-memory store today" in readme
