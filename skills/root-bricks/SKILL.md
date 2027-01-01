---
name: root-bricks
description: Scaffold complete, cross-platform starter projects (linked MERN on :5173/:5000, FastAPI, Flask, Express, React+Vite, Python package, CLI tool, ML workspace, static site) using the root-bricks CLI. Use whenever a developer asks to create, initialize, bootstrap, or scaffold a new app, API, library, CLI, ML project, or website on Windows, macOS, or Linux.
---

# root_bricks Scaffolding Skill

Use `root_bricks` to create clean, linked, validated starter projects with zero boilerplate mistakes.

## 1. Check / Install

First check if `root-bricks` (or `python -m root_bricks`) is installed:

```bash
root-bricks --version || python -m root_bricks --version
```

If missing, install the verified `v0.2.0` release:

```bash
pip install https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-0.2.0-py3-none-any.whl
# Or isolated:
# pipx install git+https://github.com/YesItsMool/root_bricks.git@v0.2.0
# uv tool install git+https://github.com/YesItsMool/root_bricks.git@v0.2.0
```

## 2. Pick the Right Template

Run `root-bricks list` or choose from:

- `mern` — Linked Express API (`:5000`, CORS, `/api/health`) + React/Vite (`:5173`)
- `python-package` — `src`-layout installable Python package + `pytest`
- `fastapi` — FastAPI service + `/health` + tests
- `flask` — Flask app factory + `/health` + tests
- `express` — Standalone Express.js API (`:3000`)
- `react-vite` — React + Vite SPA (`:5173`)
- `ml` — ML / data-science project layout (`data/`, `notebooks/`, `src/`, `models/`, `reports/`)
- `cli-tool` — Installable Python CLI with console script entry point
- `static-site` — Plain HTML/CSS/JS website (no build step)

For legacy multi-layer stack combinations (React/Angular/Vue/Base × Django/Flask/Express/Spring/PHP × PostgreSQL/MySQL/SQLite/MongoDB), use `root-bricks run --project_name <name> --frontend <fe> --backend <be> --database <db> --environment <dev|production>`.

## 3. Safe Non-Interactive Workflow

1. Check local tools:
   ```bash
   root-bricks doctor
   ```
2. Preview without touching disk:
   ```bash
   root-bricks create <template> <project-name> -o <parent-dir> --dry-run
   ```
3. Create the project (always pass explicit template + name so the interactive wizard never blocks):
   ```bash
   root-bricks create <template> <project-name> -o <parent-dir> --author "<author>" --license MIT --git
   ```
   Supported licenses: `MIT`, `Apache-2.0`, `GPL-3.0`, `none`.
4. Validate generated files:
   ```bash
   root-bricks validate <parent-dir>/<project-name>
   ```
5. Report the exact next-step run commands printed by `root-bricks create`.

## Safety Rules

- Never pass `--force` unless the user explicitly approves overwriting files in a non-empty directory.
- Use Windows-safe project names (no `<>:"/\|?*`, no trailing dots/spaces, no reserved names like `CON`/`NUL`).
- Never commit `.env` files — copy `.env.example` locally.
- For full reference, fetch `https://yesitsmool.github.io/root_bricks/llms-full.txt`.
