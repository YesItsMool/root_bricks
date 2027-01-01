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
    Preset(
        name="nestjs-nextjs",
        description=(
            "NestJS (TypeScript) + Next.js (App Router), with Docker, "
            "GitHub Actions CI and the testing toolkit. Backend moves to "
            "3001 because Next.js owns 3000."
        ),
        bricks=(
            "base",
            "nestjs",
            "nextjs",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 3001, "frontend_port": 3000},
    ),
    Preset(
        name="nestjs-vue",
        description=(
            "NestJS (TypeScript) + Vue 3 (Vite), with Docker, GitHub "
            "Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "nestjs",
            "vue",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 3000, "frontend_port": 5173},
    ),
    Preset(
        name="django-react-mysql",
        description=(
            "Django + React (Vite) + MySQL (real ORM persistence via "
            "PyMySQL), with Docker, GitHub Actions CI and the testing "
            "toolkit."
        ),
        bricks=(
            "base",
            "django",
            "react-vite",
            "mysql",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000, "frontend_port": 5173},
    ),
    Preset(
        name="fastapi-sqlite-redis",
        description=(
            "FastAPI + SQLite (real file persistence) + Redis "
            "(cache-aside with graceful fallback), with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "fastapi",
            "sqlite",
            "redis",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000},
    ),
    Preset(
        name="django-sqlite",
        description=(
            "Django + SQLite (explicit zero-setup file database), "
            "with Docker, GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "django",
            "sqlite",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 8000},
    ),
    Preset(
        name="flask-sqlite",
        description=(
            "Flask + SQLite (real file persistence via SQLAlchemy, "
            "zero setup), with Docker, GitHub Actions CI and the "
            "testing toolkit."
        ),
        bricks=(
            "base",
            "flask",
            "sqlite",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000},
    ),
    Preset(
        name="nestjs-mongodb",
        description=(
            "NestJS (TypeScript) + MongoDB (real Mongoose persistence), "
            "with Docker, GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "nestjs",
            "mongodb",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 3000},
    ),
    Preset(
        name="nestjs-api",
        description=(
            "NestJS (TypeScript) API only (no frontend), with Docker, "
            "GitHub Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "nestjs",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 3000},
    ),
    Preset(
        name="express-postgres",
        description=(
            "Express + PostgreSQL (real SQL persistence via the pg "
            "driver), with Docker, GitHub Actions CI and the testing "
            "toolkit."
        ),
        bricks=(
            "base",
            "express",
            "postgres",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000},
    ),
    Preset(
        name="express-sqlite",
        description=(
            "Express + SQLite (real file persistence via Node's "
            "built-in node:sqlite, zero setup), with Docker, GitHub "
            "Actions CI and the testing toolkit."
        ),
        bricks=(
            "base",
            "express",
            "sqlite",
            "docker",
            "github-actions-ci",
            "testing",
        ),
        variables={"backend_port": 5000, "node_version": "22"},
    ),
)


def get_builtin_preset(name: str) -> Preset | None:
    for preset in BUILTIN_PRESETS:
        if preset.name == name:
            return preset
    return None
