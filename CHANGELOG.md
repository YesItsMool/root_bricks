# Changelog

All notable changes to root_bricks. Format follows
[Keep a Changelog](https://keepachangelog.com/); versions follow SemVer.

## [0.3.0.dev1] - unreleased (feature/platform-v3, Wave 2 expansion part A)

### Added
- `django` backend brick: Django project + `items` app (models, services,
  plain-Python serializers, JSON views, admin), real ORM persistence
  (SQLite locally, PostgreSQL via parsed `DATABASE_URL`), hand-written
  initial migration, idempotent `seed_demo` command, CORS allow-list
  middleware, env-wired settings (`DJANGO_SECRET_KEY`/`DJANGO_DEBUG`/
  `DJANGO_ALLOWED_HOSTS`), 24-test Django suite.
- `flask` backend brick: layered Flask app (factory, blueprints, services,
  repositories, schemas with strict payload validation incl. unknown-field
  rejection), flask-cors, JSON error mapping, 22-test pytest suite.
- Presets `django-api`, `django-react-postgres`, `flask-api`, `flask-react`
  (ports/CORS/API URL wired like the existing presets).
- Shared wiring for the new backends: base README/.env.example/.gitignore/
  architecture doc, Docker Compose + per-stack Dockerfiles (gunicorn;
  Django migrates + seeds on boot), GitHub Actions jobs (Django migration
  check + test runner, Flask pytest), testing Makefile/scripts/docs,
  nginx `/api` proxy.
- Golden snapshots for `django-react-postgres` (60 files) and `flask-react`
  (52 files); existing `mern`/`fastapi-react-postgres` snapshots unchanged
  (shared-template edits render byte-identically for those presets).
- Tests: 503 passing (222 legacy + 281 v3), incl. generated Django/Flask
  app execution (importorskip-gated); ruff + mypy strict clean.

### Changed
- Version 0.3.0.dev1. Nothing published; `main` untouched.

## [0.3.0.dev0] - unreleased (feature/platform-v3, Wave 1 + Wave 2 core)

Complete large-scale redesign: from 9 monolithic templates to a composable
bricks platform. v2 (PR #15) kept as reference only, unmerged.

### Added
- Domain model: `ProjectSpec`, `Brick`, typed `Variable` schema
  (types/choices/regex/bounds/defaults/prompts/secrets), `Preset`.
- Dependency/conflict graph: transitive `requires`, explicit conflicts,
  exclusive-capability collisions, cycle detection with path reporting.
- Plan -> diff -> apply: in-memory rendering, duplicate-path conflict
  detection, unified diffs, transactional writes with rollback,
  managed-file updates via lockfile hashes, manifest + lockfile in every
  generated project (`.root-bricks/`).
- Registry: built-in bricks, local directories (`ROOT_BRICKS_BRICK_PATHS`,
  config `brick_paths`), entry-point plugins (`root_bricks.bricks`).
- Real Jinja2 renderer: StrictUndefined, filters, conditional files with a
  safe expression evaluator (no eval), filename templating, binary
  passthrough, lifecycle hooks (`post_apply`).
- Brick library as real directories of real files: `base`, `fastapi`
  (layered routes/services/models/schemas, own test suite), `express`,
  `react-vite`, `postgres`, `mongodb`, `docker`, `github-actions-ci`,
  `testing`; presets `mern`, `fastapi-react-postgres`, `fastapi-api`,
  `express-api` with ports/CORS/API-URL/env wired.
- CLI: `create` (flags + answers file + interactive), `list`, `info`,
  `plan`, `diff`, `validate`, `doctor`, `config`, `--json` everywhere,
  documented exit codes, `python -m root_bricks`.
- Public Python API (`root_bricks.api`).
- Tests: 261 new (unit + integration + golden snapshots for both
  full-stack presets + generated-app execution), mypy strict + ruff clean
  on new code, docs/ARCHITECTURE.md with ADRs, docs/LEGACY.md quarantine.

### Changed
- Version 0.3.0.dev0; dependencies now jinja2 + pyyaml (+ tomli on <3.11).
- README/ROADMAP rewritten around the wave plan.

### Kept
- v2 template form (`create <template> <name>`) and legacy generator
  (`run`/`interactive`) unchanged; all 222 legacy tests still pass.
- Nothing published; `main` untouched (old workflow auto-publishes to PyPI).

## [0.2.0] - unreleased (feature/platform-v2)

### Added
- v2 scaffolding engine (`root_bricks.scaffold`), cross-platform by design
  (pathlib everywhere, Windows-safe name validation, LF newlines).
- 9 built-in templates: `mern` (linked Express + React), `python-package`,
  `fastapi`, `flask`, `express`, `react-vite`, `ml`, `cli-tool`,
  `static-site` - each runnable, with README/.gitignore/licence/tests.
- CLI: `list`, `create`/`init`/`new` (interactive + non-interactive),
  `--dry-run`, `--force` overwrite protection, `--git`, `--author`,
  `--license` (MIT/Apache-2.0/GPL-3.0/none), `--description`,
  `--template-dir` custom local templates, `--config` defaults file,
  `doctor`, `validate`, `--version`, `python -m root_bricks`.
- Answers file `.root-bricks.json` in every generated project (no secrets).
- Docs: per-OS usage, research comparison, roadmap, safe CI draft
  (tests/lint/build matrix; PyPI publish only on release, never on push).

### Changed
- Python >= 3.10 (was >= 3.9). Beta status, OS classifiers for
  Windows/macOS/Linux.

### Kept
- Legacy full-stack generator (`run` / `interactive`) and its test suite.

## [0.1.0]
- Alpha: full-stack stack-picker generator (React/Angular/Vue/Base x
  Django/Flask/Express/Spring/PHP x PostgreSQL/MySQL/SQLite/MongoDB),
  Jinja2 templates, environment setup, logging.
