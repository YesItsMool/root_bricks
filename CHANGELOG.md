# Changelog

All notable changes to root_bricks. Format follows
[Keep a Changelog](https://keepachangelog.com/); versions follow SemVer.

## [0.3.0] - 2027-01-02

First stable release of the composable **bricks** platform (superseding
`v0.2.0` while keeping v2 templates and legacy commands compatible).
Includes all Wave 1 foundation, Wave 2 web/database persistence wiring, and
Wave 3A orthogonal ML/DL/MLOps/AI bricks plus advanced CLI tooling.

### Added
- **21 composable bricks & 24 linked presets**, including 4 new strictly
  orthogonal AI/ML bricks (each requires only `base`, owns a disjoint
  top-level directory, runs offline with stdlib defaults, and includes
  AI-tool guidance comments):
  - `ml` (`ml_pipeline`): synthetic tabular data, scaling/features,
    JSON-only estimator (no pickle), train/eval/predict CLI, `ML_TASK` /
    `ML_SEED` env overrides.
  - `pytorch` (`dl_trainer`): CPU/CUDA/MPS auto-detection, Windows/MPS-safe
    `num_workers=0`, SHA-256 checkpoint manifests, `weights_only=True`,
    `PYTORCH_*` env overrides.
  - `mlops` (`mlops_kit`): `JSONLTracker` + lazy `MLflowTracker` fallback
    warning + `log_run()`, atomic Windows-safe `ModelRegistry`,
    PSI/mean-shift drift CLI, serving contract.
  - `ai-rag` (`rag_engine`): offline `mock` provider + stdlib
    OpenAI/Gemini (`x-goog-api-key`)/Anthropic/Ollama adapters,
    `_NoRedirectHandler`, 10 MiB response cap, URL userinfo rejection,
    secret redaction, TF-IDF retriever, golden QA eval harness.
- **6 new ML/DL/MLOps/AI presets**: `ml-pipeline`, `pytorch-starter`,
  `mlops-platform`, `mlops-api`, `ai-rag-api`, `ai-rag-fullstack`.
- **Golden-safe stack linking**: conditional Compose profiles (Debian-slim
  CPU Dockerfiles, `ml_artifacts` mount, `127.0.0.1`-bound MLflow, Ollama
  DNS), FastAPI routes (`/api/{ml,dl,mlops,rag}` returning clean `503` on
  missing optional deps/prompts and redacted `artifact_path`), testing
  targets, and CI jobs.
- **Advanced CLI (CLI-first, AI-agent ready)**:
  - `root-bricks add <brick...>`: symlink-safe orphan detection/`--prune`,
    transitive secret discovery, `DERIVED_VARIABLES` stripping, `"***"`
    secret preservation, idempotency, conflict exit `4`, `--dry-run`,
    `--diff`, `--force`, `--no-hooks`, `--json`.
  - `root-bricks explain` (alias `graph`): `--project`, `--preset`,
    `--brick`, `--all`, `--format ascii|mermaid|json`, pure 7-bit ASCII,
    sanitized Mermaid IDs, ports/URLs/env/services wiring summary.
  - `root-bricks schema [target]`: zero-dep Draft 2020-12 JSON Schema
    export (`all|cli|manifest|lockfile|brick|answers|config|catalog`,
    `--out FILE`).
  - Post-create wiring summary in `create` and `_result_data` bug fix
    (resolved bricks + `lockfile_path`).
- **CI upgrade**: `mypy src` (Ubuntu 3.12), extended v3 CLI smoke checks,
  and Tier-2 `Generated Apps (real web/DB/ML deps, offline CPU)` job.

### Fixed
- Shared Windows path/name validator (`core/paths.py`) enforcing reserved
  names, illegal characters, control chars, trailing dots/spaces, and
  drive/backslash rejection across plan/CLI/renderer/loader.
- LF & UTF-8 determinism in `answers.py`, `manifest.py` (with `.tmp`
  cleanup), `hooks.py`; `.ps1`/`.bat`/`.cmd` no longer marked executable.
- Python 3.10 `sys.version_info >= (3, 11)` `tomllib`/`tomli` guard across
  `cli/config.py`, `cli/app.py`, and `scaffold/engine.py`.
- Removed stray tracked `Dockerfile` and `src/root_bricks/cli/testedbackup.md`,
  fixed `.gitignore` `/lib/`, isolated `tests/test_env_setup.py`.
- Self-audit fixes across `mlops_kit.log_run()`, env var overrides,
  Compose mounts/`OLLAMA_BASE_URL`/MLflow bind, `artifact_path` redaction,
  RAG `prompts/` `503`, HTTP redirect/size/userinfo guards, `add.py`
  symlink/idempotency handling, and `lockfile` schema alignment.

### Verified
- GitHub Actions run `53297319212`: **13/13 jobs passed** (Ubuntu, Windows,
  macOS × Python 3.10–3.13 + Tier-2 `Generated Apps` job); `ruff` clean,
  `mypy src` (`0` errors in 68 source files), `pytest` (`604 passed, 11 skipped`),
  Tier-2 real-deps (`57 passed` + `1 passed`), clean-venv wheel smoke tests
  on all OSes, and all 9 existing golden snapshots byte-for-byte unchanged.

## [0.3.0.dev7] - unreleased (feature/platform-v3, Wave 2 Node persistence)

### Added
- Real SQL persistence for Express, closing the last persistence seam:
  with the postgres, mysql or sqlite brick, items persist through
  `src/repositories/sql-items.js` (PostgreSQL via `pg`, MySQL via
  `mysql2`, SQLite via Node's built-in `node:sqlite` — no extra
  dependency, Node >= 22.5 pinned in package engines, Dockerfile and
  CI). The repository creates the `items` table if missing (matching
  `db/*/init.sql`, case-insensitive unique name at the database
  level), seeds only when empty, escapes LIKE wildcards in search,
  and translates unique-name races (PostgreSQL 23505, MySQL
  ER_DUP_ENTRY, SQLite UNIQUE) into API 409. Startup connects
  (retrying while the database container boots), seeds, then
  listens; shutdown closes the pool/file.
- New `express-postgres` and `express-sqlite` presets (18 presets
  total). Generated SQLite tests run against a throwaway file with
  no server; generated PostgreSQL/MySQL tests skip without
  `DATABASE_URL_TEST` and generated CI provides service containers.
  All nine golden snapshots are byte-identical.

### Verified
- Generated Express + SQLite: npm install, own suite 8/8 (7 HTTP +
  repository seed/CRUD/unique-name/search-escape/ping). Persistence
  across a process restart proven live: item created over HTTP
  (duplicate name -> 409), server killed and rebooted, item read
  back, seeds not duplicated, `/api/health/ready` counts 3.
  Generated Express + PostgreSQL: suite skips honestly without
  `DATABASE_URL_TEST` (1 pass, 7 skipped); all three SQL variants
  pass `node --check`. Live PostgreSQL/MySQL not run (no servers on
  this VM; generated CI services cover them). Docker images not
  built (no Docker CLI), Windows/macOS not run-tested.
- Version 0.3.0.dev7. Nothing published; `main` untouched. Next:
  Wave 3 auth bricks.

## [0.3.0.dev6] - unreleased (feature/platform-v3, Wave 2 Node persistence)

### Added
- Real MongoDB persistence for NestJS, replacing the in-memory seam:
  the items repository is now an abstract async surface
  (`items.repository.ts`) bound in `items.module.ts` to a Mongoose
  implementation when the mongodb brick is selected
  (`mongoose-items.repository.ts` + `item.schema.ts`: API-matching
  field limits, case-insensitive unique-name collation index matching
  `db/mongodb/init.js`, string ObjectId `id` shape, connect + index
  build + seed-only-when-empty on module init, disconnect on shutdown,
  duplicate-key race -> API 409, regex-escaped search). Without a
  database brick the in-memory implementation (same surface, numeric
  ids) stays. The items service/controller and health readiness are
  async; unit tests run against the memory implementation.
- New `nestjs-mongodb` preset (16 presets total). Generated e2e tests
  run against a real MongoDB when `MONGODB_URI_TEST` is set and skip
  loudly without it; generated CI provides a MongoDB 7 service
  container for NestJS + MongoDB projects.
- Golden snapshots `nestjs-nextjs`/`nestjs-vue` regenerated
  deliberately (async service surface); the other seven goldens are
  byte-identical.

### Verified
- Generated NestJS + MongoDB: typecheck clean, unit 8/8, e2e 8/8
  against a real mongod 8.3.16; without `MONGODB_URI_TEST` e2e skips
  (8 skipped) instead of faking persistence. Persistence across a
  process restart proven live: item created over HTTP (duplicate name
  -> 409), server killed and rebooted, item read back, demo seeds not
  duplicated, `/api/health/ready` counts through the store.
  NestJS without a database brick: typecheck clean, unit 8/8, e2e 8/8
  on the memory repository. Docker images not built (no Docker CLI),
  Windows/macOS not run-tested.
- Version 0.3.0.dev6. Nothing published; `main` untouched. Express SQL
  driver is the remaining persistence item, then Wave 3 auth bricks.

## [0.3.0.dev5] - unreleased (feature/platform-v3, Wave 2 Node persistence)

### Added
- Real MongoDB persistence for Express, replacing the in-memory seam:
  Express + MongoDB now persists through a Mongoose model
  (`src/models/item.js`: API-matching field limits, case-insensitive
  unique-name collation index matching `db/mongodb/init.js`, string
  `id` API shape) and repository
  (`src/repositories/mongoose-items.js`: seed-only-when-empty,
  duplicate-key race -> API 409, regex-escaped search, readiness ping).
  The items service is async over a repository surface; without the
  mongodb brick an in-memory repository with the same surface stays
  (numeric ids, resets on restart). Startup connects, builds indexes,
  seeds if empty, then listens; `/api/health/ready` counts through the
  store. Item ids are ObjectId-shaped when MongoDB is selected.
- Generated tests: item + repository suites run against a real MongoDB
  when `MONGODB_URI_TEST` is set (each test file isolates in its own
  database) and skip loudly without it; generated CI now provides a
  MongoDB 7 service container for Express + MongoDB projects.
- Golden snapshot `mern` regenerated deliberately (46 files, +3
  persistence files and wiring); the other eight goldens are
  byte-identical.

### Verified
- Generated MERN backend suite 11/11 against a real mongod (items HTTP
  suite + repository suite: seed-once, CRUD, DB-enforced
  case-insensitive uniqueness, invalid ids, ping); Express without a
  database brick 7/7 on the memory repository. Persistence across a
  process restart proven live: item created over HTTP, server killed
  and rebooted, item read back, demo seeds not duplicated. Without
  `MONGODB_URI_TEST` the Mongo suites skip (2 pass, 9 skipped) instead
  of faking persistence. Docker images not built (no Docker CLI),
  Windows/macOS not run-tested.
- NestJS repository swap and an Express SQL driver are the remaining
  persistence items (next wave, before Wave 3 auth bricks).

### Changed
- Version 0.3.0.dev5. Nothing published; `main` untouched.

## [0.3.0.dev4] - unreleased (feature/platform-v3, Wave 2 persistence wiring)

### Added
- Real database persistence for the Python backends, replacing the
  in-memory seam: FastAPI + PostgreSQL/MySQL and Flask +
  PostgreSQL/MySQL/SQLite now persist through a sync SQLAlchemy 2.0
  repository (`app/repositories/sqlalchemy_items.py`, same surface as
  the in-memory repository; sync because the service layer is sync).
  `DATABASE_URL` selects the engine (`postgresql://` -> psycopg 3,
  `mysql://` -> PyMySQL + utf8mb4, `sqlite:///` file), the `items`
  table it creates matches `db/<engine>/init.sql` column for column
  (case-insensitive unique name, CHECK constraints, indexes) so the
  Compose init script and `create_all` may run in either order, demo
  rows seed only when the table is empty, connect retries while the
  database boots, and a duplicate-name race surfaces as the API's 409
  via `DuplicateItemNameError` instead of a 500. Without a SQL
  database brick the in-memory repository stays; FastAPI + SQLite
  keeps its stdlib `sqlite3` repository unchanged.
- Generated tests isolate on a throwaway SQLite file by default, and
  generated CI now runs the FastAPI/Flask suites against real
  PostgreSQL/MySQL service containers when those bricks are selected
  (the same suite, `DATABASE_URL` pointed at the service). Each
  generated app also gains repository-level tests (URL normalization,
  seed-once + restart persistence, CRUD, DB-enforced uniqueness,
  reset).
- Preset `flask-sqlite` (17 bricks, 15 presets): zero-setup real file
  persistence. Golden snapshot added (42 files);
  `fastapi-react-postgres` golden regenerated deliberately (57 files,
  +2 persistence files and wiring); the other seven goldens are
  byte-identical.

### Verified
- Generated FastAPI+PostgreSQL-configured suite 21/21 and Flask+SQLite
  27/27 (repository tests included), ruff clean in both; Flask+
  PostgreSQL-configured 27/27 and FastAPI+MySQL+Redis 24/24 also run.
  Persistence across a process restart proven for Flask+SQLite (real
  `backend/data/app.db`) and for the FastAPI SQLAlchemy repository
  pointed at a SQLite file. Live PostgreSQL/MySQL servers were NOT
  run (none on the VM; generated CI services cover them), Docker
  images not built, Windows/macOS not run-tested.
- Express + Mongoose and the NestJS repository swap are the remaining
  persistence items (next wave, before Wave 3 auth bricks).

### Changed
- Version 0.3.0.dev4. Nothing published; `main` untouched.

## [0.3.0.dev3] - unreleased (feature/platform-v3, Wave 2 expansion part C)

### Added
- `mysql` database brick: idempotent init SQL (items table, stored
  generated-column case-insensitive unique name, CHECK constraints,
  utf8mb4, seed rows), `database_url` wiring
  (`mysql://app:app@localhost:3306/{package_name}`), Compose service
  (mysql:8.4, healthcheck, volume, init mount), CI MySQL service for
  Django tests. Django parses `mysql://` into
  `django.db.backends.mysql` (utf8mb4 + strict sql_mode) with the
  pure-Python PyMySQL driver registered as the `MySQLdb` shim;
  FastAPI/Flask/Express/NestJS get env + driver dependency wiring.
- `sqlite` database brick: explicit file database
  (`sqlite:///./data/app.db`), idempotent init SQL (WAL, lower(name)
  unique index, updated_at trigger, seed), git-ignored `data/` + `*.db`,
  Compose named volume at `/app/data`. FastAPI persists for real via a
  new conditional `sqlite_items` repository (stdlib sqlite3, WAL,
  seed-only-when-empty, same surface as the in-memory repository);
  Django makes its SQLite path explicit and creates the data directory
  on boot; Flask gets env wiring.
- `redis` cache brick: `redis_url` + `redis_cache_ttl` variables,
  Compose service (redis:7-alpine, AOF persistence, healthcheck),
  operations docs. FastAPI caches item lists cache-aside
  (`app/core/cache.py`, keyed by search/paging, invalidated on every
  mutation) with graceful fallback to a process-local cache when Redis
  is empty/unreachable, so the app and its tests run with no server;
  Django uses Redis as cache backend when `REDIS_URL` is set, local
  memory otherwise; Flask/Express/NestJS get env + client dependency.
- Presets `django-react-mysql`, `fastapi-sqlite-redis`, `django-sqlite`
  (17 bricks, 14 presets total). Primary databases (postgres/mysql/
  sqlite/mongodb) are mutually exclusive via `primary-database`; Redis
  (`cache`) combines with any of them.
- Shared wiring: base README/.env.example/.gitignore/architecture,
  Docker Compose + Dockerfiles (SQLite data dir), GitHub Actions
  service containers (MySQL for Django, Redis for FastAPI), testing
  docs + Makefile `db-init`/`cache-flush` targets.
- Golden snapshots for `django-react-mysql` (60 files) and
  `fastapi-sqlite-redis` (46 files); existing snapshots unchanged
  (shared-template edits render byte-identically for the old presets).
- Tests: 546 passing (222 legacy + 324 v3); ruff clean repo-wide,
  mypy strict clean (64 files).
- Generated apps verified on Linux: FastAPI+SQLite+Redis suite 23/23
  (16 base + 4 SQLite repository + 3 cache, fake Redis + fallback),
  real SQLite persistence across a process restart (created row still
  present, seeds not duplicated), boot + serve with an unreachable
  Redis (memory fallback); Django+SQLite migrate + seed + 24 tests on
  the real file; Django+MySQL settings parse to the MySQL backend and
  its 24 tests pass on the SQLite fallback. Live MySQL/Redis servers
  were NOT run (no server binaries/Docker CLI on the VM; CI service
  containers cover them), Docker images not built, Windows/macOS not
  run-tested.

### Changed
- Version 0.3.0.dev3. Nothing published; `main` untouched.

## [0.3.0.dev2] - unreleased (feature/platform-v3, Wave 2 expansion part B)

### Added
- `nestjs` backend brick: NestJS 11 + TypeScript (modules/controllers/
  services/repository, class-validator DTOs with unknown-field rejection,
  env-driven config, CORS allow-list, exception filter normalising errors
  to `{detail}`), items CRUD + health/readiness, Jest unit suite and
  supertest e2e suite.
- `nextjs` frontend brick: Next.js 15 App Router (server page shell +
  client items panel, components, API client with `detail`/`message`
  error parsing), same-origin `/api` rewrites to `API_PROXY_TARGET`,
  node:test client tests.
- `vue` frontend brick: Vue 3 + Vite (views/components/`useItems`
  composable, API client), `/api` dev proxy, node:test client tests.
- Presets `nestjs-api`, `nestjs-nextjs` (backend 3001, Next.js 3000),
  `nestjs-vue` (14 bricks, 11 presets total).
- Shared wiring for the new stack: base README/.env.example/.gitignore/
  architecture doc, Docker Compose + Dockerfiles (NestJS multi-stage
  build, Next.js Node server, Vue via nginx with `/api` proxy), GitHub
  Actions jobs (NestJS typecheck/Jest/e2e/build, Next/Vue test+build),
  testing Makefile/scripts/docs, Dependabot npm entries.
- Golden snapshots for `nestjs-nextjs` (54 files) and `nestjs-vue`
  (56 files); existing snapshots unchanged (shared-template edits render
  byte-identically for the old presets).
- Tests: 523 passing (222 legacy + 301 v3), incl. generated Next/Vue
  client tests executed via node:test; ruff + mypy strict clean.
- Generated apps verified by actually installing and running them on
  Linux: NestJS typecheck + Jest unit 8/8 + e2e 8/8 + build + live boot
  smoke (health/items/POST/CORS/404 detail), Next.js tests 11/11 +
  production build + live rewrite proxy to NestJS, Vue tests 6/6 + Vite
  build + live dev-proxy to NestJS. Wheel (345 files, all 56 new brick
  files) installed in a clean venv; create + validate OK. Docker images
  not built (no Docker CLI); Windows/macOS not run-tested.

### Changed
- Version 0.3.0.dev2. Nothing published; `main` untouched.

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

## [0.2.0] - 2026-12-31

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
