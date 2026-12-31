"""NestJS + Next.js + Vue bricks: composition, wiring, generated JS checks.

The generated NestJS app needs npm-installed TypeScript dependencies, so its
Jest suites run in the generated project's CI (and are verified per wave by
installing and running them), not inside this pytest suite. The generated
Next.js/Vue API-client tests are dependency-free node:test suites, so they
do run here when Node is available.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from root_bricks.api import create_project, list_bricks, plan_project
from root_bricks.cli import main
from root_bricks.core.model import ProjectSpec
from root_bricks.errors import ConflictError

VARIABLES = {"author": "Brick Test", "description": "Nest/Next/Vue demo"}


def _spec(
    preset: str | None = None,
    bricks: tuple[str, ...] = (),
    target: Path | None = None,
) -> ProjectSpec:
    return ProjectSpec(
        name="demo-app",
        preset=preset,
        bricks=bricks,
        variables=dict(VARIABLES),
        target_dir=target,
    )


def _contents(preset: str) -> dict[str, str]:
    plan = plan_project(_spec(preset=preset))
    return {a.path: a.content.decode("utf-8") for a in plan.actions}


def test_new_brick_metadata() -> None:
    bricks = {b.name: b for b in list_bricks()}
    nest = bricks["nestjs"]
    assert nest.category == "backend"
    assert nest.exclusive == ("backend",)
    assert "base" in nest.requires
    nest_vars = {v.name: v for v in nest.variables}
    assert nest_vars["backend_port"].default == 3000
    assert nest_vars["node_version"].default == "20"
    for name, port in (("nextjs", 3000), ("vue", 5173)):
        brick = bricks[name]
        assert brick.category == "frontend"
        assert brick.exclusive == ("frontend",)
        assert "base" in brick.requires
        variables = {v.name: v for v in brick.variables}
        assert variables["frontend_port"].default == port
        assert variables["node_version"].default == "20"


@pytest.mark.parametrize(
    ("preset", "backend_port", "frontend_port", "markers"),
    [
        (
            "nestjs-api",
            3000,
            None,
            [
                "backend/src/main.ts",
                "backend/src/app.module.ts",
                "backend/src/items/items.controller.ts",
                "backend/src/items/items.service.ts",
                "backend/src/items/dto/create-item.dto.ts",
                "backend/src/health/health.controller.ts",
                "backend/test/app.e2e-spec.ts",
                "backend/tsconfig.json",
            ],
        ),
        (
            "nestjs-nextjs",
            3001,
            3000,
            [
                "backend/src/main.ts",
                "frontend/app/page.jsx",
                "frontend/app/layout.jsx",
                "frontend/components/ItemsPanel.jsx",
                "frontend/lib/api.js",
                "frontend/next.config.mjs",
            ],
        ),
        (
            "nestjs-vue",
            3000,
            5173,
            [
                "backend/src/main.ts",
                "frontend/src/App.vue",
                "frontend/src/views/ItemsView.vue",
                "frontend/src/components/ItemForm.vue",
                "frontend/src/composables/useItems.js",
                "frontend/src/api/client.js",
                "frontend/vite.config.js",
            ],
        ),
    ],
)
def test_new_preset_plan_wiring(
    preset: str,
    backend_port: int,
    frontend_port: int | None,
    markers: list[str],
) -> None:
    plan = plan_project(_spec(preset=preset))
    paths = {a.path for a in plan.actions}
    for marker in markers:
        assert marker in paths, marker
    assert plan.context["backend_port"] == backend_port
    assert plan.context["api_base_url"] == f"http://localhost:{backend_port}"
    if frontend_port is not None:
        assert plan.context["frontend_port"] == frontend_port
        assert plan.context["cors_origins"] == f"http://localhost:{frontend_port}"
    contents = {a.path: a.content.decode("utf-8") for a in plan.actions}
    # Docker + CI + testing layers know about the new stack.
    assert "backend:" in contents["docker-compose.yml"]
    assert "/api/health" in contents["docker-compose.yml"]
    assert "dist/main.js" in contents["backend/Dockerfile"]
    assert "Backend (NestJS)" in contents[".github/workflows/ci.yml"]
    assert "BACKEND_PORT" in contents[".env.example"]
    assert "CORS_ORIGINS" in contents[".env.example"]
    assert "npm run test:e2e" in contents["Makefile"]
    # Every generated package.json / YAML file parses.
    for path, text in contents.items():
        if path.endswith("package.json"):
            json.loads(text)
    yaml.safe_load(contents["docker-compose.yml"])
    yaml.safe_load(contents[".github/workflows/ci.yml"])
    yaml.safe_load(contents[".github/dependabot.yml"])


def test_nestjs_nextjs_port_split_and_rewrite_wiring() -> None:
    contents = _contents("nestjs-nextjs")
    # Next.js owns 3000, so NestJS moves to 3001; CORS allows the Next origin.
    assert "BACKEND_PORT=3001" in contents[".env.example"]
    assert "CORS_ORIGINS=http://localhost:3000" in contents[".env.example"]
    # Browser calls same-origin /api; Next rewrites server-side. In Compose
    # the rewrite target is the backend service, locally it is localhost.
    assert "NEXT_PUBLIC_API_URL=\n" in contents[".env.example"]
    assert "API_PROXY_TARGET=http://localhost:3001" in contents[".env.example"]
    assert 'API_PROXY_TARGET: "http://backend:3001"' in contents["docker-compose.yml"]
    assert '"3000:3000"' in contents["docker-compose.yml"]
    assert "next start" in contents["frontend/Dockerfile"]
    # Next.js is a Node server, not a static nginx site.
    assert "frontend/nginx.conf" not in contents
    assert "Frontend (Next.js)" in contents[".github/workflows/ci.yml"]
    # NestJS error shape is normalised to {detail} for the frontend client.
    assert "detail" in contents["backend/src/common/http-exception.filter.ts"]


def test_nestjs_vue_nginx_and_vite_wiring() -> None:
    contents = _contents("nestjs-vue")
    assert "VITE_API_URL=http://localhost:3000" in contents[".env.example"]
    assert "CORS_ORIGINS=http://localhost:5173" in contents[".env.example"]
    assert '"5173:80"' in contents["docker-compose.yml"]
    # nginx serves the Vue build and proxies /api to the NestJS container.
    assert "proxy_pass http://backend:3000;" in contents["frontend/nginx.conf"]
    assert "Frontend (Vue 3 + Vite)" in contents[".github/workflows/ci.yml"]
    # Vue mustaches must not survive rendering (Jinja would have eaten or
    # rejected them); dynamic text uses v-text bindings instead.
    for path, text in contents.items():
        if path.endswith(".vue"):
            assert "{{" not in text, path


@pytest.mark.parametrize(
    "pair",
    [("nestjs", "express"), ("nestjs", "fastapi"), ("nextjs", "vue"),
     ("nextjs", "react-vite"), ("vue", "react-vite")],
)
def test_exclusive_capability_conflicts(pair: tuple[str, str]) -> None:
    with pytest.raises(ConflictError):
        plan_project(_spec(bricks=pair))


def test_cli_create_and_validate_new_presets(
    tmp_path: Path, capsys: pytest.CaptureFixture
) -> None:
    for preset in ("nestjs-api", "nestjs-nextjs", "nestjs-vue"):
        out = tmp_path / preset
        code = main(
            [
                "create",
                "shop-app",
                "--preset",
                preset,
                "--yes",
                "--no-hooks",
                "-o",
                str(out),
                "--json",
            ]
        )
        assert code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload
        assert (out / "shop-app" / "backend" / "src" / "main.ts").is_file()
        assert main(["validate", str(out / "shop-app")]) == 0
        capsys.readouterr()
    assert main(["info", "nestjs", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)
    capsys.readouterr()


def test_generated_javascript_syntax(tmp_path: Path) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available")
    checked = 0
    for preset in ("nestjs-nextjs", "nestjs-vue"):
        target = tmp_path / preset / "demo-app"
        create_project(_spec(preset=preset, target=target), run_hooks=False)
        for js in sorted(target.rglob("*.js")) + sorted(target.rglob("*.mjs")):
            if "node_modules" in js.parts:
                continue
            proc = subprocess.run(
                [node, "--check", str(js)], capture_output=True, text=True, timeout=60
            )
            assert proc.returncode == 0, f"{js}: {proc.stderr}"
            checked += 1
    assert checked >= 8


@pytest.mark.parametrize("preset", ["nestjs-nextjs", "nestjs-vue"])
def test_generated_frontend_client_tests_pass(tmp_path: Path, preset: str) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available")
    target = tmp_path / "demo-app"
    create_project(_spec(preset=preset, target=target), run_hooks=False)
    test_files = sorted(
        str(p.relative_to(target / "frontend"))
        for p in (target / "frontend" / "tests").glob("*.test.mjs")
    )
    assert test_files
    proc = subprocess.run(
        [node, "--test", *test_files],
        cwd=target / "frontend",
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "pass" in proc.stdout
