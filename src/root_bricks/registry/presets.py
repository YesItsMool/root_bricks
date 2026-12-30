"""Built-in presets: named brick bundles with wiring variables."""

from __future__ import annotations

from ..core.model import Preset

__all__ = ["BUILTIN_PRESETS", "get_builtin_preset"]

BUILTIN_PRESETS: tuple[Preset, ...] = (
    Preset(
        name="mern",
        description=(
            "MongoDB + Express + React (Vite) + Node, with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "express",
            "react-vite",
            "mongodb",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000, "frontend_port": 5173},
    ),
    Preset(
        name="fastapi-react-postgres",
        description=(
            "FastAPI + React (Vite) + PostgreSQL, with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "fastapi",
            "react-vite",
            "postgres",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000, "frontend_port": 5173},
    ),
    Preset(
        name="fastapi-api",
        description=(
            "FastAPI + PostgreSQL API only (no frontend), with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "fastapi",
            "postgres",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000},
    ),
    Preset(
        name="express-api",
        description=(
            "Express + MongoDB API only (no frontend), with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "express",
            "mongodb",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000},
    ),
    Preset(
        name="django-react-postgres",
        description=(
            "Django + React (Vite) + PostgreSQL (real ORM persistence), "
            "with Docker, GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "django",
            "react-vite",
            "postgres",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000, "frontend_port": 5173},
    ),
    Preset(
        name="django-api",
        description=(
            "Django + PostgreSQL API only (no frontend), with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "django",
            "postgres",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000},
    ),
    Preset(
        name="flask-react",
        description=(
            "Flask + React (Vite), with Docker, GitHub Actions CI and "
            "the testing toolkit."
        ),
        bricks=(
            "base",
            "flask",
            "react-vite",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000, "frontend_port": 5173},
    ),
    Preset(
        name="flask-api",
        description=(
            "Flask API only (no frontend), with Docker, GitHub Actions "
            "CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "flask",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000},
    ),
)


def get_builtin_preset(name: str) -> Preset | None:
    for preset in BUILTIN_PRESETS:
        if preset.name == name:
            return preset
    return None
