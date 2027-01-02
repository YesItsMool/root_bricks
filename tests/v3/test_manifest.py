"""Manifest + lockfile tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from root_bricks.core.apply import apply_plan
from root_bricks.core.manifest import (
    is_managed_file,
    managed_hashes,
    read_lockfile,
    read_manifest,
)
from root_bricks.core.model import ProjectSpec
from root_bricks.core.plan import build_plan
from root_bricks.errors import ValidationError
from root_bricks.registry import Registry


def _applied(registry: Registry, tmp_path: Path) -> Path:
    spec = ProjectSpec(
        name="demo-app",
        bricks=("fastapi", "postgres"),
        target_dir=tmp_path / "out",
        variables={"author": "Mulchand"},
    )
    apply_plan(build_plan(spec, registry))
    return tmp_path / "out"


def test_manifest_contents(standard_registry: Registry, tmp_path: Path) -> None:
    target = _applied(standard_registry, tmp_path)
    manifest = read_manifest(target)
    assert manifest is not None
    assert manifest["schema_version"] == 1
    assert manifest["project_name"] == "demo-app"
    assert manifest["preset"] is None
    assert [b["name"] for b in manifest["bricks"]] == ["base", "fastapi", "postgres"]
    assert manifest["variables"]["author"] == "Mulchand"
    assert manifest["variables"]["backend_port"] == 8000
    # Secret variable is redacted; internal context keys are absent.
    assert manifest["variables"]["database_url"] == "***"
    assert "bricks" not in manifest["variables"]
    assert manifest["created_at"]
    assert manifest["root_bricks_version"]


def test_lockfile_contents(standard_registry: Registry, tmp_path: Path) -> None:
    target = _applied(standard_registry, tmp_path)
    lock = read_lockfile(target)
    assert lock is not None
    assert lock["bricks"]["fastapi"] == "1.0.0"
    files = {entry["path"]: entry for entry in lock["files"]}
    main = files["backend/app/main.py"]
    assert main["brick"] == "fastapi"
    expected = hashlib.sha256(
        (target / "backend/app/main.py").read_bytes()
    ).hexdigest()
    assert main["sha256"] == expected


def test_read_missing_metadata_returns_none(tmp_path: Path) -> None:
    assert read_manifest(tmp_path) is None
    assert read_lockfile(tmp_path) is None
    assert managed_hashes(tmp_path) == {}
    assert is_managed_file(tmp_path, "README.md") is False


def test_corrupt_metadata_raises(tmp_path: Path) -> None:
    meta = tmp_path / ".root-bricks"
    meta.mkdir()
    (meta / "manifest.json").write_text("{not json")
    with pytest.raises(ValidationError, match="unreadable"):
        read_manifest(tmp_path)


def test_is_managed_file(standard_registry: Registry, tmp_path: Path) -> None:
    target = _applied(standard_registry, tmp_path)
    assert is_managed_file(target, "README.md") is True
    (target / "README.md").write_text("edited\n")
    assert is_managed_file(target, "README.md") is False
    assert is_managed_file(target, "not-generated.txt") is False


def test_created_at_preserved_on_reapply(
    standard_registry: Registry, tmp_path: Path
) -> None:
    target = _applied(standard_registry, tmp_path)
    first = read_manifest(target)
    assert first is not None
    spec = ProjectSpec(
        name="demo-app",
        bricks=("fastapi", "postgres"),
        target_dir=target,
        variables={"backend_port": 9000},
    )
    apply_plan(build_plan(spec, standard_registry))
    second = read_manifest(target)
    assert second is not None
    assert second["created_at"] == first["created_at"]
    assert second["variables"]["backend_port"] == 9000


def test_metadata_is_valid_json_on_disk(
    standard_registry: Registry, tmp_path: Path
) -> None:
    target = _applied(standard_registry, tmp_path)
    for name in ("manifest.json", "lock.json"):
        data = json.loads((target / ".root-bricks" / name).read_text())
        assert data["schema_version"] == 1
