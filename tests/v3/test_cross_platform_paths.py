"""Cross-platform filename, path, and executable-bit safety tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from root_bricks.core.model import ProjectSpec
from root_bricks.core.paths import validate_conditional_path, validate_project_name
from root_bricks.core.plan import build_plan
from root_bricks.errors import RenderError, ValidationError
from root_bricks.registry import Registry
from root_bricks.render import Renderer


@pytest.mark.parametrize(
    "bad_name",
    ["CON", "nul.txt", "COM1", "LPT9.app", "bad:name", "foo*", "end.", "end ", "../x"],
)
def test_windows_unsafe_project_names_rejected(
    standard_registry: Registry, tmp_path: Path, bad_name: str
) -> None:
    assert validate_project_name(bad_name) is not None
    with pytest.raises(ValidationError):
        build_plan(
            ProjectSpec(name=bad_name, bricks=("base",), target_dir=tmp_path / "out"),
            standard_registry,
        )


@pytest.mark.parametrize(
    "bad_path",
    ["/abs/file.py", "C:/win/file.py", "C:\\win\\file.py", "a\\b.py", "../escape.py"],
)
def test_conditional_path_validation(bad_path: str) -> None:
    assert validate_conditional_path(bad_path) is not None


def test_renderer_rejects_windows_reserved_segment(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick("demo", files={"{{ target }}/file.txt": "hi\n"})
    registry = make_registry()
    with pytest.raises(RenderError, match="reserved Windows"):
        Renderer().render_brick(
            registry.get("demo"),
            {"target": "CON", "bricks": frozenset({"demo"})},
        )


def test_ps1_not_marked_executable(
    make_brick: Callable, make_registry: Callable
) -> None:
    make_brick(
        "demo",
        files={
            "scripts/test.sh": "#!/bin/sh\necho ok\n",
            "scripts/test.ps1": "Write-Output ok\n",
        },
    )
    registry = make_registry()
    rendered = {f.path: f for f in Renderer().render_brick(registry.get("demo"), {})}
    assert rendered["scripts/test.sh"].executable is True
    assert rendered["scripts/test.ps1"].executable is False
