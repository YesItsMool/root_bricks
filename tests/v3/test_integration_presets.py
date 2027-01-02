"""Integration tests: real bricks, real presets, generated apps actually run.

Golden snapshots pin the exact file set + content hashes of the
full-stack presets. Regenerate deliberately (review the diff!) with:

    PYTHONPATH=src python -c "...plan_project... write tests/v3/golden/*.json"

(see git history / docs/ARCHITECTURE.md ADR-0006).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from root_bricks.api import create_project, list_bricks, list_presets, plan_project
from root_bricks.cli import main
from root_bricks.core.manifest import read_lockfile, read_manifest
from root_bricks.core.model import ProjectSpec

GOLDEN_DIR = Path(__file__).parent / "golden"
VARIABLES = {"author": "Golden Test", "description": "Golden demo"}


def _spec(preset: str, target: Path | None = None) -> ProjectSpec:
    return ProjectSpec(
        name="demo-app", preset=preset, variables=dict(VARIABLES), target_dir=target
    )


@pytest.mark.parametrize(
    "preset",
    [
        "fastapi-react-postgres",
        "mern",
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
    ],
)
def test_preset_matches_golden_snapshot(preset: str) -> None:
    golden = json.loads((GOLDEN_DIR / f"{preset}.json").read_text(encoding="utf-8"))
    assert golden["preset"] == preset
    assert golden["project"] == "demo-app"
    plan = plan_project(_spec(preset))
    actual = {a.path: a.sha256 for a in plan.actions}
    assert actual == golden["files"]


def test_registry_has_core_bricks_and_presets() -> None:
    assert {b.name for b in list_bricks()} == {
        "base",
        "django",
        "docker",
        "express",
        "fastapi",
        "flask",
        "github-actions-ci",
        "mongodb",
        "nestjs",
        "nextjs",
        "postgres",
        "react-vite",
        "testing",
        "vue",
        "mysql",
        "sqlite",
        "redis",
        "ml",
        "pytorch",
        "mlops",
        "ai-rag",
    }
    assert {p.name for p in list_presets()} == {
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


@pytest.mark.parametrize(
    "preset",
    [
        "fastapi-react-postgres",
        "mern",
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
    ],
)
def test_preset_creates_linked_project(tmp_path: Path, preset: str) -> None:
    target = tmp_path / "demo-app"
    result = create_project(_spec(preset, target), run_hooks=False)
    assert result.target == target
    manifest = read_manifest(target)
    assert manifest is not None and manifest["preset"] == preset
    lock = read_lockfile(target)
    assert lock is not None and len(lock["files"]) == len(result.written)
    # Frontend is wired to the backend and CORS allows the frontend origin.
    env_example = (target / ".env.example").read_text(encoding="utf-8")
    if preset in (
        "fastapi-react-postgres",
        "mern",
        "django-react-postgres",
        "flask-react",
        "nestjs-vue",
        "django-react-mysql",
    ):
        assert "VITE_API_URL=http://localhost:" in env_example
        vite = (target / "frontend" / "vite.config.js").read_text(encoding="utf-8")
        assert "localhost:" in vite and "/api" in vite
    if preset == "nestjs-nextjs":
        # Next.js: browser calls same-origin /api; the server rewrites it.
        assert "API_PROXY_TARGET=http://localhost:3001" in env_example
        next_config = (target / "frontend" / "next.config.mjs").read_text(
            encoding="utf-8"
        )
        assert "/api/:path*" in next_config and "API_PROXY_TARGET" in next_config
    compose = (target / "docker-compose.yml").read_text(encoding="utf-8")
    assert "backend:" in compose and "healthcheck" in compose


def test_reapply_is_idempotent_and_add_brick_works(tmp_path: Path) -> None:
    target = tmp_path / "demo-app"
    create_project(
        ProjectSpec(name="demo-app", bricks=("fastapi",), variables=dict(VARIABLES),
                    target_dir=target),
        run_hooks=False,
    )
    # Re-applying the same spec changes nothing (managed files).
    again = create_project(
        ProjectSpec(name="demo-app", bricks=("fastapi",), variables=dict(VARIABLES),
                    target_dir=target),
        run_hooks=False,
    )
    assert again.written == ()
    # Adding bricks later (wave-4 `add` preview): managed files may update,
    # new brick files appear, manifest records the new composition.
    grown = create_project(
        ProjectSpec(name="demo-app", bricks=("fastapi", "postgres", "docker"),
                    variables=dict(VARIABLES), target_dir=target),
        run_hooks=False,
    )
    assert (target / "db" / "postgres" / "init.sql").is_file()
    assert (target / "docker-compose.yml").is_file()
    assert grown.written  # something actually changed
    manifest = read_manifest(target)
    assert manifest is not None
    assert {b["name"] for b in manifest["bricks"]} >= {"fastapi", "postgres", "docker"}


def test_generated_fastapi_app_tests_pass(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    target = tmp_path / "demo-app"
    create_project(_spec("fastapi-api", target), run_hooks=False)
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests"],
        cwd=target / "backend",
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "passed" in proc.stdout


def test_generated_javascript_syntax(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available")
    checked = 0
    for preset in ("mern", "fastapi-react-postgres"):
        target = tmp_path / preset / "demo-app"
        create_project(_spec(preset, target), run_hooks=False)
        for js in target.rglob("*.js"):
            if "node_modules" in js.parts:
                continue
            proc = subprocess.run(
                [node, "--check", str(js)], capture_output=True, text=True, timeout=60
            )
            assert proc.returncode == 0, f"{js}: {proc.stderr}"
            checked += 1
    assert checked >= 10


def test_cli_create_preset_json_and_validate(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    code = main(
        [
            "create",
            "shop-app",
            "--preset",
            "mern",
            "--yes",
            "--no-hooks",
            "-o",
            str(tmp_path),
            "--set",
            "author=CLI Test",
            "--json",
        ]
    )
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert (tmp_path / "shop-app" / "backend" / "src" / "app.js").is_file()
    assert payload  # non-empty machine-readable result
    assert main(["validate", str(tmp_path / "shop-app")]) == 0
    assert "OK" in capsys.readouterr().out
    assert main(["doctor", "--project", str(tmp_path / "shop-app")]) == 0
