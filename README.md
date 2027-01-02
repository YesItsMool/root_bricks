# root_bricks

[![CI](https://github.com/YesItsMool/root_bricks/actions/workflows/python-package.yml/badge.svg)](https://github.com/YesItsMool/root_bricks/actions/workflows/python-package.yml)
[![PyPI](https://img.shields.io/pypi/v/root-bricks)](https://pypi.org/project/root-bricks/)
[![Python](https://img.shields.io/pypi/pyversions/root-bricks)](https://pypi.org/project/root-bricks/)
[![Docs](https://img.shields.io/badge/Docs-GitHub%20Pages-2563eb)](https://yesitsmool.github.io/root_bricks/)
[![llms.txt](https://img.shields.io/badge/AI-llms.txt-7c3aed)](https://yesitsmool.github.io/root_bricks/llms.txt)
[![Release](https://img.shields.io/github/v/release/YesItsMool/root_bricks)](https://github.com/YesItsMool/root_bricks/releases/latest)
[![License: GPL v3+](https://img.shields.io/badge/License-GPLv3%2B-blue.svg)](LICENSE)

A composable project-assembly platform. Instead of picking one monolithic
template, you compose **bricks** — backend, frontend, database, docker, CI,
testing — and root_bricks resolves them through a dependency graph into a
complete, linked, production-shaped project: ports, CORS, API URL and env
vars already wired, generated code layered (routes/services/models) and
tested, plus a manifest + lockfile so the project can be inspected,
validated, extended and upgraded over its life.

> Status: **`v0.3.0` — Composable Bricks Platform** (21 bricks, 24 presets:
> full-stack web + SQL/NoSQL/Redis persistence + orthogonal `ml`, `pytorch`,
> `mlops`, and `ai-rag` bricks + `add`/`explain`/`schema` CLI; see
> [ROADMAP.md](ROADMAP.md) & [CHANGELOG.md](CHANGELOG.md)).
> Install: **[PyPI](https://pypi.org/project/root-bricks/)** &bull;
> **[Live Docs](https://yesitsmool.github.io/root_bricks/)** &bull;
> **[v0.2.0 Complete Manual PDF (14 pages)](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-v0.2.0-Complete-Manual.pdf)** &bull;
> **[v0.2.0 Quick Reference PDF (2 pages)](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-v0.2.0-Quick-Reference.pdf)**.
> The v2 template engine and legacy generator remain compatible; see
> "Compatibility" below.

## Quick start

```bash
# Install from PyPI (or: pipx install root-bricks | uvx root-bricks list)
pip install root-bricks

# Full-stack preset: FastAPI + React-Vite + Postgres + Docker + CI + testing
root-bricks create my-app --preset fastapi-react-postgres

# MERN: Express + React-Vite + MongoDB + Docker + CI + testing
root-bricks create shop --preset mern --yes

# Orthogonal ML / DL / MLOps / AI-RAG presets (offline stdlib defaults)
root-bricks create rag-app --preset ai-rag-fullstack --yes
root-bricks create ml-proj --preset ml-pipeline --yes

# Compose your own & extend an existing project later
root-bricks create api-only --brick fastapi --brick postgres --brick docker
root-bricks add mlops -C ./ml-proj --dry-run
root-bricks add mlops -C ./ml-proj

# Inspect, visualize, and export JSON Schema (great for AI agents & GUIs)
root-bricks explain --preset ai-rag-fullstack --format mermaid
root-bricks schema all --out root-bricks-schema.json

# Preview before writing anything (plan = file list, diff = unified diff)
root-bricks plan my-app --preset mern
root-bricks diff my-app --preset mern

# Explore
root-bricks list                 # bricks, presets, legacy templates
root-bricks info fastapi         # variables, requirements, conflicts
root-bricks doctor               # toolchain + registry health check
root-bricks validate ./my-app    # manifest + lockfile hash check
```

`python -m root_bricks` works everywhere `root-bricks` does. Every command
accepts `--json` for machine-readable output and uses documented exit codes
(0 ok, 1 runtime/not-found, 2 usage, 3 validation, 4 brick conflict).
Windows PowerShell, macOS and Linux are all supported; see
[docs/USAGE.md](docs/USAGE.md) or the [live docs site](https://yesitsmool.github.io/root_bricks/).

## How it works

```
ProjectSpec ──► resolve ──► variables ──► render ──► plan ──► apply
 (name,        dependency   merge +      Jinja2     file     transactional
  bricks/       graph,       derived      per brick  actions  write +
  preset,      conflicts,   wiring       + cond.    + diff   rollback +
  variables)   cycles                    files               manifest/lock
```

- **Bricks** are real directories (`src/root_bricks/bricks/<name>/`) with a
  `brick.toml` (version, category, `requires`/`conflicts`/`provides`/
  `exclusive` capabilities, typed variable schema, conditional files, hooks)
  and a `files/` tree of real template files. No templates-as-strings.
- **Shared variable contract**: bricks agree on names (`backend_port`,
  `frontend_port`, `api_base_url`, `cors_origins`, `database_url`,
  `mongodb_uri`, …) so composition wires itself. Derived values are computed
  by the engine and can be overridden.
- **Plan → diff → apply** (Terraform-style): nothing is written until you
  apply; apply is transactional with rollback; overwriting files you edited
  is refused unless `--force`; files root_bricks manages (lockfile hash
  match) can be updated safely — that's what makes `add`/`update` possible.
- **Registry**: built-in bricks, local directories
  (`ROOT_BRICKS_BRICK_PATHS`, config `brick_paths`), and installed plugins
  via the `root_bricks.bricks` entry-point group.
- **Answers files** (YAML/JSON/TOML) + `--set key=value` + interactive
  prompts + user config defaults, in that precedence order.

## Built-in bricks (21)

| Brick | Category | What you get |
|---|---|---|
| `base` | base | README, LICENSE, .gitignore, .env.example, architecture doc — all conditional on the selected stack |
| `fastapi` | backend | Layered FastAPI app (routes/services/models/schemas/repositories), pydantic-settings config, CORS from env, items CRUD, TestClient test suite, optional `/api/{ml,dl,mlops,rag}` routes |
| `express` | backend | ESM Express app (routes/services/middleware), node:test suite, Mongoose on MongoDB, SQL repository on PostgreSQL/MySQL/SQLite |
| `django` | backend | Django project + `items` app (models/services/serializers/views), real ORM persistence (SQLite locally, PostgreSQL/MySQL via `DATABASE_URL`), migrations, seed command, CORS middleware, Django test suite |
| `flask` | backend | Layered Flask app (factory/blueprints/services/repositories/schemas), flask-cors, strict payload validation, pytest suite |
| `nestjs` | backend | NestJS (TypeScript) modules/controllers/services, Mongoose persistence with the mongodb brick, class-validator DTOs, `{detail}` exception filter, Jest unit + supertest e2e suites |
| `react-vite` | frontend | React + Vite app, `/api` proxy to the backend, API client, item list UI with loading/error states |
| `nextjs` | frontend | Next.js App Router app, server-side `/api` rewrites to the backend, items panel UI, node:test client tests |
| `vue` | frontend | Vue 3 + Vite app (views/components/composables), `/api` proxy, items UI, node:test client tests |
| `postgres` | database | init SQL (schema, indexes, seed), `database_url` wiring |
| `mongodb` | database | init script (collections, indexes, seed), `mongodb_uri` wiring |
| `mysql` | database | init SQL (generated-column unique name, seed), Django ORM wiring via `DATABASE_URL` + PyMySQL |
| `sqlite` | database | file DB schema/seed, explicit `DATABASE_URL`; FastAPI persists for real (stdlib sqlite3, WAL), Django ORM explicit |
| `redis` | database | cache brick: `REDIS_URL` wiring, FastAPI cache-aside with in-memory fallback, Django cache backend |
| `ml` | ml | Orthogonal tabular ML brick (`ml/`, `ml_pipeline`): synthetic dataset, scaling, JSON-only estimator (no pickle), train/eval/predict CLI, pytest |
| `pytorch` | ml | Orthogonal PyTorch brick (`pytorch/`, `dl_trainer`): CPU/CUDA/MPS auto-detect, SHA-256 checkpoint manifests, `weights_only=True`, decoupled trainer/predictor, pytest |
| `mlops` | mlops | Orthogonal MLOps brick (`mlops/`, `mlops_kit`): `JSONLTracker` + lazy `MLflowTracker`, atomic `ModelRegistry`, PSI/mean-shift drift CLI, serving contract, pytest |
| `ai-rag` | ai | Orthogonal RAG brick (`ai-rag/`, `rag_engine`): offline `mock` + stdlib OpenAI/Gemini/Anthropic/Ollama adapters, SSRF/redirect/size guards, TF-IDF retriever, golden QA eval harness, pytest |
| `docker` | infra | docker-compose with conditional services/healthchecks/volumes, Debian-slim CPU Dockerfiles, nginx for the frontend |
| `github-actions-ci` | ci | Conditional CI jobs per selected stack + dependabot |
| `testing` | testing | Makefile targets, test scripts (sh + PowerShell), testing guide, pre-commit |

Presets (21 bricks, 24 presets): `mern`, `fastapi-react-postgres`,
`fastapi-api`, `express-api`, `django-react-postgres`, `django-api`,
`flask-react`, `flask-api`, `nestjs-nextjs`, `nestjs-vue`, `nestjs-api`,
`nestjs-mongodb`, `django-react-mysql`, `fastapi-sqlite-redis`,
`django-sqlite`, `flask-sqlite`, `express-postgres`, `express-sqlite`,
`ml-pipeline`, `pytorch-starter`, `mlops-platform`, `mlops-api`,
`ai-rag-api`, `ai-rag-fullstack`.

Generated apps are verified in this repo's CI: the core matrix runs across
Ubuntu, Windows, and macOS (Python 3.10–3.13) plus a Tier-2
`Generated Apps (real web/DB/ML deps, offline CPU)` job that executes the
generated FastAPI/Django/Flask/SQLAlchemy/ML/AI suites with real dependencies.
Nine full-stack presets are also pinned by golden snapshots (expanding in
Wave 3B).

## Python API

```python
from root_bricks.api import add_bricks, create_project, explain_project, plan_project
from root_bricks.core.model import ProjectSpec

spec = ProjectSpec(name="my-app", preset="mern",
                   variables={"author": "You", "backend_port": 5001})
plan = plan_project(spec)          # inspect plan.actions / plan.diff(...)
result = create_project(spec)      # transactional write + manifest/lockfile
```

## Compatibility

- v2 form still works: `root-bricks create fastapi my-api -o DIR`,
  `init`/`new` aliases, `--dry-run`, legacy templates in `list`.
- Legacy full-stack generator: `root-bricks run --project_name ...` and
  `root-bricks interactive` are unchanged (see [docs/LEGACY.md](docs/LEGACY.md)).
- Python ≥ 3.10 on Windows, macOS, and Linux (pathlib, LF newlines,
  Windows-safe names via `core/paths.py`). CI publishes to PyPI only when a
  GitHub Release is published.

## Development

```bash
pip install -e ".[dev]"
python -m pytest -q        # legacy + v3 suites
ruff check src tests
mypy src                   # strict on new code; legacy overrides documented
```

Architecture and decision records: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Wave plan: [ROADMAP.md](ROADMAP.md). Changelog: [CHANGELOG.md](CHANGELOG.md).
Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).

## Use with AI Assistants & Coding Agents

`root_bricks` includes standard machine-readable docs and instruction files so
**Gemini, Claude Code, ChatGPT/Codex, DeepSeek, Cursor, and GitHub Copilot**
can understand and run it safely:

- [`llms.txt`](https://yesitsmool.github.io/root_bricks/llms.txt) &amp;
  [`llms-full.txt`](https://yesitsmool.github.io/root_bricks/llms-full.txt) —
  [`llmstxt.org`](https://llmstxt.org/) index and complete single-file Markdown
  reference for LLMs and AI search.
- [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), [`GEMINI.md`](GEMINI.md),
  [`.github/copilot-instructions.md`](.github/copilot-instructions.md), and
  [`.cursor/rules/root-bricks.mdc`](.cursor/rules/root-bricks.mdc).
- [`skills/root-bricks/SKILL.md`](skills/root-bricks/SKILL.md) — reusable Agent
  Skill (`doctor` → `create --dry-run` → `create` → `validate`).

## License

The `root_bricks` CLI itself is licensed under GNU General Public License v3
or later (`GPL-3.0-or-later`) - see [LICENSE](LICENSE). Generated projects
use whatever license you choose via `--license` (`MIT`, `Apache-2.0`,
`GPL-3.0`, or `none`).
