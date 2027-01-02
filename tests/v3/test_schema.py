"""Tests for ``root-bricks schema`` contract export."""

from __future__ import annotations

import json
from pathlib import Path

from root_bricks.cli import main
from root_bricks.cli.app import _HANDLERS


def test_schema_all_includes_every_handler_and_schemas(capsys) -> None:
    rc = main(["schema", "all"])
    assert rc == 0
    bundle = json.loads(capsys.readouterr().out)
    assert bundle["schema_version"] == 1
    assert set(bundle["schemas"]) == {
        "manifest",
        "lockfile",
        "brick",
        "answers",
        "config",
    }
    exported = set()
    for cmd in bundle["cli"]["commands"]:
        exported.add(cmd["name"])
        exported.update(cmd["aliases"])
    assert set(_HANDLERS).issubset(exported)


def test_schema_catalog_is_portable(capsys) -> None:
    rc = main(["schema", "catalog"])
    assert rc == 0
    catalog = json.loads(capsys.readouterr().out)
    assert catalog["registry_available"] is True
    assert catalog["bricks"]
    for brick in catalog["bricks"]:
        assert "path" not in brick
        assert "variables_schema" in brick


def test_schema_out_writes_lf_utf8(tmp_path: Path, capsys) -> None:
    dest = tmp_path / "contracts" / "manifest.json"
    rc = main(["schema", "manifest", "--out", str(dest), "--json"])
    assert rc == 0
    raw = dest.read_bytes()
    assert b"\r\n" not in raw
    data = json.loads(raw.decode("utf-8"))
    assert data["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert "project_name" in data["required"]
