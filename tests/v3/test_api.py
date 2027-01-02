"""Public API tests."""

from __future__ import annotations

import sys
import types
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from root_bricks import api
from root_bricks.core.model import ProjectSpec
from root_bricks.errors import ValidationError
from root_bricks.registry import Registry


def test_list_bricks_and_presets(standard_registry: Registry) -> None:
    assert {b.name for b in api.list_bricks(standard_registry)} >= {
        "base",
        "fastapi",
        "express",
    }
    assert {p.name for p in api.list_presets(standard_registry)} == {
        "mern",
        "fastapi-react-postgres",
        "fastapi-api",
        "express-api",
        "django-react-postgres",
        "django-api",
        "flask-react",
        "flask-api",
        "nestjs-nextjs",
        "nestjs-vue",
        "nestjs-api",
        "nestjs-mongodb",
        "django-react-mysql",
        "fastapi-sqlite-redis",
        "django-sqlite",
        "flask-sqlite",
        "express-postgres",
        "express-sqlite",
        "ml-pipeline",
        "pytorch-starter",
        "mlops-platform",
        "mlops-api",
        "ai-rag-api",
        "ai-rag-fullstack",
    }


def test_plan_and_create_project(
    standard_registry: Registry, tmp_path: Path
) -> None:
    spec = ProjectSpec(
        name="demo",
        bricks=("express", "mongodb", "react-vite"),
        target_dir=tmp_path / "demo",
    )
    plan = api.plan_project(spec, standard_registry)
    assert plan.context["backend_port"] == 5000
    assert not (tmp_path / "demo").exists()

    result = api.create_project(spec, registry=standard_registry)
    assert (tmp_path / "demo/backend/src/index.js").exists()
    assert result.manifest_path.is_file()


def test_validate_brick(make_brick: Callable) -> None:
    brick_dir = make_brick("demo", files={"a.txt": "a"})
    brick = api.validate_brick(brick_dir)
    assert brick.name == "demo"


def test_validate_brick_requires_files_dir(make_brick: Callable) -> None:
    brick_dir = make_brick("meta", write_files_dir=False)
    with pytest.raises(ValidationError, match="files/"):
        api.validate_brick(brick_dir)


def test_doctor_delegates_to_cli_doctor(monkeypatch: pytest.MonkeyPatch) -> None:
    """api.doctor lazily imports cli.doctor.run_doctor (parallel module)."""

    @dataclass
    class FakeCheck:
        name: str
        status: str
        detail: str

    @dataclass
    class FakeReport:
        checks: list = field(default_factory=list)

        @property
        def ok(self) -> bool:
            return all(c.status != "fail" for c in self.checks)

    fake_module = types.ModuleType("root_bricks.cli.doctor")
    fake_module.DoctorReport = FakeReport  # type: ignore[attr-defined]
    fake_module.run_doctor = (  # type: ignore[attr-defined]
        lambda target=None: FakeReport(
            checks=[FakeCheck("python", "ok", "3.12")]
        )
    )
    monkeypatch.setitem(sys.modules, "root_bricks.cli.doctor", fake_module)
    report = api.doctor()
    assert report.ok is True
    assert report.checks[0].name == "python"


def test_core_package_lazy_exports() -> None:
    import root_bricks.core as core

    assert core.Plan is not None
    assert core.build_plan is not None
    assert core.Variable(name="x").name == "x"
    with pytest.raises(AttributeError):
        core.does_not_exist  # noqa: B018
