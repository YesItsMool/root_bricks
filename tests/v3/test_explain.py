"""Tests for ``root-bricks explain`` (and ``graph`` alias)."""

from __future__ import annotations

import json
from pathlib import Path

from root_bricks.cli import main


def test_explain_registry_all_json_and_mermaid(capsys) -> None:
    rc = main(["explain", "--all", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["command"] == "explain"
    assert data["mode"] == "registry"
    names = {n["name"] for n in data["nodes"]}
    assert {"base", "fastapi", "express", "postgres"}.issubset(names)
    assert "flowchart TD" in data["mermaid"]

    rc = main(["graph", "--all", "--format", "mermaid"])
    assert rc == 0
    mermaid = capsys.readouterr().out
    assert mermaid.startswith("flowchart TD\n")
    assert "react_vite[" in mermaid


def test_explain_preset_wiring_and_conditionals(capsys) -> None:
    rc = main(["explain", "shop", "--preset", "fastapi-react-postgres", "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["mode"] == "selection"
    assert data["project_name"] == "shop"
    assert data["wiring"]["ports"]["backend_port"] == 8000
    assert "DATABASE_URL" in data["wiring"]["env_vars"]
    assert "backend" in data["wiring"]["services"]
    assert isinstance(data["conditionals"], list)
    assert data["conditionals"]


def test_explain_existing_project_ascii_safe(tmp_path: Path, capsys) -> None:
    assert main(["create", "demo", "--preset", "fastapi-api", "-o", str(tmp_path), "--yes"]) == 0
    capsys.readouterr()

    rc = main(["explain", "--project", str(tmp_path / "demo")])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.isascii()
    assert "Project: demo" in out
    assert "Wiring:" in out
    assert "backend_port=8000" in out


def test_explain_rejects_all_with_project(tmp_path: Path, capsys) -> None:
    rc = main(["explain", "--all", "--project", str(tmp_path), "--json"])
    assert rc == 2
