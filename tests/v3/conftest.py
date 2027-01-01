"""Shared fixtures for v3 engine tests.

Fixture bricks are written into tmp dirs (brick.toml + files/) so the
engine tests never depend on the real built-in bricks data.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from root_bricks.registry import Registry


@pytest.fixture(autouse=True)
def mock_subprocess_run():
    """Shadow the legacy tests/conftest.py autouse mock of subprocess.run.

    v3 tests exercise real subprocesses (post-apply hooks, generated-app
    test runs), so the mock must not apply here.
    """
    yield None


def _toml_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_toml_value(item) for item in value) + "]"
    return json.dumps(str(value))


def brick_toml(
    name: str,
    *,
    version: str = "1.0.0",
    category: str = "base",
    description: str | None = None,
    requires: tuple[str, ...] = (),
    conflicts: tuple[str, ...] = (),
    provides: tuple[str, ...] = (),
    exclusive: tuple[str, ...] = (),
    tags: tuple[str, ...] = (),
    variables: list[dict[str, Any]] | None = None,
    conditionals: list[tuple[str, str]] | None = None,
    hooks: dict[str, list[str]] | None = None,
) -> str:
    lines = [
        "[brick]",
        f"name = {_toml_value(name)}",
        f"version = {_toml_value(version)}",
        f"category = {_toml_value(category)}",
        f"description = {_toml_value(description or f'{name} brick')}",
    ]
    for key, values in (
        ("requires", requires),
        ("conflicts", conflicts),
        ("provides", provides),
        ("exclusive", exclusive),
        ("tags", tags),
    ):
        if values:
            lines.append(f"{key} = {_toml_value(list(values))}")
    for variable in variables or []:
        lines.append("")
        lines.append("[[variables]]")
        for key, value in variable.items():
            lines.append(f"{key} = {_toml_value(value)}")
    for path, when in conditionals or []:
        lines.append("")
        lines.append("[[conditional]]")
        lines.append(f"path = {_toml_value(path)}")
        lines.append(f"when = {_toml_value(when)}")
    if hooks:
        lines.append("")
        lines.append("[hooks]")
        for event, commands in hooks.items():
            lines.append(f"{event} = {_toml_value(commands)}")
    return "\n".join(lines) + "\n"


@pytest.fixture
def bricks_root(tmp_path: Path) -> Path:
    root = tmp_path / "bricks"
    root.mkdir()
    return root


@pytest.fixture
def make_brick(bricks_root: Path) -> Callable[..., Path]:
    """Factory: write a fixture brick under bricks_root, return its dir."""

    def _make(
        name: str,
        *,
        files: dict[str, str | bytes] | None = None,
        toml: str | None = None,
        root: Path | None = None,
        write_files_dir: bool = True,
        **toml_kwargs: Any,
    ) -> Path:
        brick_dir = (root or bricks_root) / name
        brick_dir.mkdir(parents=True, exist_ok=True)
        (brick_dir / "brick.toml").write_text(
            toml if toml is not None else brick_toml(name, **toml_kwargs),
            encoding="utf-8",
            newline="\n",
        )
        if write_files_dir:
            files_dir = brick_dir / "files"
            files_dir.mkdir(exist_ok=True)
            for rel, content in (files or {}).items():
                destination = files_dir / rel
                destination.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(content, bytes):
                    destination.write_bytes(content)
                else:
                    destination.write_text(content, encoding="utf-8", newline="\n")
        return brick_dir

    return _make


@pytest.fixture
def make_registry(bricks_root: Path) -> Callable[..., Registry]:
    """Factory: a Registry over fixture bricks only (no builtin/env/plugins)."""

    def _make(*dirs: Path, **kwargs: Any) -> Registry:
        kwargs.setdefault("include_builtin", False)
        kwargs.setdefault("include_entry_points", False)
        kwargs.setdefault("include_env", False)
        return Registry(list(dirs) if dirs else [bricks_root], **kwargs)

    return _make


@pytest.fixture
def standard_bricks(make_brick: Callable[..., Path]) -> None:
    """A small but realistic brick set: base + two backends + db + frontend."""
    make_brick(
        "base",
        category="base",
        provides=("base",),
        variables=[
            {"name": "project_name", "type": "str", "required": True},
            {"name": "description", "type": "str", "default": ""},
            {"name": "author", "type": "str", "default": ""},
            {
                "name": "license",
                "type": "choice",
                "choices": ["MIT", "Apache-2.0", "GPL-3.0", "proprietary"],
                "default": "MIT",
            },
        ],
        files={
            "README.md.j2": "# {{ project_name }}\n\n{{ description }}\n",
            ".gitignore": "__pycache__/\n",
        },
    )
    make_brick(
        "fastapi",
        category="backend",
        requires=("base",),
        provides=("backend", "python"),
        exclusive=("backend",),
        tags=("api", "python"),
        variables=[
            {
                "name": "backend_port",
                "type": "int",
                "default": 8000,
                "minimum": 1,
                "maximum": 65535,
            },
            {"name": "python_version", "type": "str", "default": "3.12"},
        ],
        files={
            "backend/app/main.py.j2": (
                "PORT = {{ backend_port }}\n"
                "API = '{{ api_base_url }}'\n"
                "CORS = '{{ cors_origins }}'\n"
            ),
            "backend/requirements.txt": "fastapi\n",
        },
    )
    make_brick(
        "express",
        category="backend",
        requires=("base",),
        provides=("backend", "node"),
        exclusive=("backend",),
        tags=("api", "node"),
        variables=[
            {
                "name": "backend_port",
                "type": "int",
                "default": 5000,
                "minimum": 1,
                "maximum": 65535,
            },
            {"name": "node_version", "type": "str", "default": "20"},
        ],
        files={"backend/src/index.js.j2": "const port = {{ backend_port }};\n"},
    )
    make_brick(
        "postgres",
        category="database",
        requires=("base",),
        provides=("database", "postgres"),
        variables=[
            {
                "name": "database_url",
                "type": "str",
                "default": "postgresql://app:app@localhost:5432/{project_slug}",
                "secret": True,
            }
        ],
        files={"db/postgres/init.sql.j2": "-- {{ project_slug }}\n"},
    )
    make_brick(
        "mongodb",
        category="database",
        requires=("base",),
        provides=("database", "mongodb"),
        variables=[
            {
                "name": "mongodb_uri",
                "type": "str",
                "default": "mongodb://localhost:27017/{project_slug}",
            }
        ],
        files={"db/mongodb/init.js.j2": "// {{ project_slug }}\n"},
    )
    make_brick(
        "react-vite",
        category="frontend",
        requires=("base",),
        provides=("frontend",),
        exclusive=("frontend",),
        variables=[
            {"name": "frontend_port", "type": "int", "default": 5173},
        ],
        files={
            "frontend/src/App.jsx.j2": (
                "export const api = '{{ api_base_url }}';\n"
            )
        },
    )


@pytest.fixture
def standard_registry(
    standard_bricks: None, make_registry: Callable[..., Registry]
) -> Registry:
    return make_registry()
