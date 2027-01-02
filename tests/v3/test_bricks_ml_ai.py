"""Integration tests for orthogonal ML, PyTorch, MLOps, and AI-RAG bricks."""

from __future__ import annotations

import ast
import itertools
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from root_bricks.api import create_project, plan_project
from root_bricks.core.model import ProjectSpec
from root_bricks.registry import Registry

if sys.version_info >= (3, 11):
    import tomllib
else:  # Python 3.10
    import tomli as tomllib

ML_AI_BRICKS = ("ml", "pytorch", "mlops", "ai-rag")
ML_AI_PRESETS = (
    "ml-pipeline",
    "pytorch-starter",
    "mlops-platform",
    "mlops-api",
    "ai-rag-api",
    "ai-rag-fullstack",
)


def _offline_env() -> dict[str, str]:
    env = dict(os.environ)
    for key in ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        env.pop(key, None)
    env.update(
        {
            "CUDA_VISIBLE_DEVICES": "",
            "AI_PROVIDER": "mock",
            "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1",
            "MPLBACKEND": "Agg",
        }
    )
    return env


def test_ml_ai_bricks_metadata_and_no_gitkeep() -> None:
    reg = Registry()
    for name in ML_AI_BRICKS:
        brick = reg.get(name)
        assert brick.requires == ("base",)
        assert brick.conflicts == ()
        assert brick.exclusive == ()
        assert brick.files_dir.is_dir()
        for f in brick.files_dir.rglob("*"):
            if f.is_file():
                assert f.name != ".gitkeep"
                assert "." in f.name


def test_all_16_subsets_compose_cleanly() -> None:
    reg = Registry()
    for r in range(len(ML_AI_BRICKS) + 1):
        for combo in itertools.combinations(ML_AI_BRICKS, r):
            bricks = ("base", *combo)
            plan = plan_project(
                ProjectSpec(name="combo-app", bricks=bricks, target_dir=Path("combo-app")),
                reg,
            )
            assert set(bricks).issubset(set(plan.bricks))


@pytest.mark.parametrize("preset", ML_AI_PRESETS)
def test_ml_ai_presets_parse_cleanly(preset: str, tmp_path: Path) -> None:
    target = tmp_path / "demo-app"
    create_project(
        ProjectSpec(
            name="demo-app",
            preset=preset,
            variables={"author": "CI", "description": "Offline check"},
            target_dir=target,
        )
    )
    for path in target.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        elif path.suffix in (".yml", ".yaml"):
            yaml.safe_load(path.read_text(encoding="utf-8"))
        elif path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".toml":
            tomllib.loads(path.read_text(encoding="utf-8"))
        assert b"\r\n" not in path.read_bytes(), f"CRLF found in {path}"


@pytest.mark.parametrize(
    ("preset", "subdir"),
    [
        ("ml-pipeline", "ml"),
        ("pytorch-starter", "pytorch"),
        ("mlops-platform", "mlops"),
        ("ai-rag-api", "ai-rag"),
    ],
)
def test_generated_ml_ai_suites_pass_offline(
    preset: str, subdir: str, tmp_path: Path
) -> None:
    target = tmp_path / "demo-app"
    create_project(
        ProjectSpec(name="demo-app", preset=preset, target_dir=target)
    )
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(target / subdir),
        env=_offline_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    assert proc.returncode == 0, f"{preset}/{subdir} failed:\n{proc.stdout}\n{proc.stderr}"


def test_generated_ml_train_and_rag_eval_cli_offline(tmp_path: Path) -> None:
    env = _offline_env()
    target = tmp_path / "workbench"
    create_project(
        ProjectSpec(
            name="workbench",
            bricks=("base", "ml", "mlops", "ai-rag"),
            target_dir=target,
        )
    )
    ml_dir = target / "ml"
    ml_env = {**env, "PYTHONPATH": str(ml_dir / "src")}
    train = subprocess.run(
        [sys.executable, "-m", "ml_pipeline.train", "--config", "configs/train.yaml"],
        cwd=str(ml_dir),
        env=ml_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert train.returncode == 0, train.stderr
    assert (ml_dir / "artifacts" / "model.json").is_file()

    rag_dir = target / "ai-rag"
    rag_env = {**env, "PYTHONPATH": str(rag_dir / "src")}
    ev = subprocess.run(
        [sys.executable, "-m", "rag_engine.eval"],
        cwd=str(rag_dir),
        env=rag_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    assert ev.returncode == 0, ev.stderr
    report = json.loads(ev.stdout)
    assert report["hit_rate"] >= 0.8
    assert report["citation_rate"] == 1.0


def test_generated_ai_rag_api_backend_tests_if_deps_installed(tmp_path: Path) -> None:
    pytest.importorskip("fastapi")
    pytest.importorskip("httpx")
    pytest.importorskip("pydantic_settings")
    target = tmp_path / "rag-api"
    create_project(
        ProjectSpec(name="rag-api", preset="ai-rag-api", target_dir=target)
    )
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(target / "backend"),
        env=_offline_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    assert proc.returncode == 0, f"{proc.stdout}\n{proc.stderr}"
