# Roadmap — v3 wave plan

root_bricks is being rebuilt as a composable project-assembly platform
(bricks + dependency graph + plan/diff/apply + lifecycle tooling) in
continuous waves. Each wave ends green: tests pass, committed to
`feature/platform-v3`, draft PR updated, summary reported. The loop does
not declare itself done — every wave is a real, verified increment.
Architecture: docs/ARCHITECTURE.md. Research: docs/RESEARCH.md.

## Wave 1 — Foundation ✅ (0.3.0.dev0)
- [x] Domain model (ProjectSpec, Brick, Variable schema), dependency/
      conflict graph with cycle detection
- [x] Plan -> diff -> apply, transactional writer with rollback,
      manifest + lockfile
- [x] Registry (built-in + local dirs + entry-point plugins)
- [x] Jinja2 renderer (filters, conditional files, filename templating,
      binary passthrough), lifecycle hooks
- [x] CLI skeleton with --json + exit codes, public Python API

## Wave 2 — Brick library core ✅ core landed, expanding
- [x] base, fastapi, express, react-vite, postgres, mongodb, docker,
      github-actions-ci, testing as real directories
- [x] Linked presets: mern, fastapi-react-postgres, fastapi-api, express-api
- [x] Django + Flask backends (0.3.0.dev1) with presets django-api,
      django-react-postgres, flask-api, flask-react; Django persists via
      the ORM (SQLite/PostgreSQL), Flask mirrors the layered structure
- [x] NestJS backend + Next.js/Vue frontends (0.3.0.dev2) with presets
      nestjs-api, nestjs-nextjs, nestjs-vue; generated apps installed and
      run (Jest unit+e2e, Next/Vue production builds)
- [x] Databases: MySQL + SQLite + Redis (0.3.0.dev3) with presets
      django-react-mysql, fastapi-sqlite-redis, django-sqlite; FastAPI
      persists to a real SQLite file and caches item lists in Redis
      (cache-aside, in-memory fallback), Django parses mysql:// via
      PyMySQL; primary databases mutually exclusive, Redis combinable
- [ ] More backends (Spring), frontends (Angular)
- [x] Persistence wiring, Python stacks (0.3.0.dev4): FastAPI +
      PostgreSQL/MySQL and Flask + PostgreSQL/MySQL/SQLite persist via
      sync SQLAlchemy repositories (schema matches db/*/init.sql,
      seed-only-when-empty, CI runs suites against real DB services);
      FastAPI + SQLite keeps its stdlib repository; new flask-sqlite
      preset (15 presets)
- [x] Persistence wiring, Express + Mongoose (0.3.0.dev5): MongoDB
      model/repository (case-insensitive unique name at the DB level,
      seed-only-when-empty, duplicate race -> 409, CI runs the suite
      against a real MongoDB service); memory repository (same async
      surface) when no database brick is selected
- [x] Persistence wiring, NestJS + Mongoose (0.3.0.dev6): abstract
      repository surface, Mongoose implementation (connect/index/seed
      on module init, duplicate race -> 409), new nestjs-mongodb
      preset (16 presets); memory implementation stays without a
      database brick
- [x] Persistence wiring, Express SQL (0.3.0.dev7): one SQL repository
      for PostgreSQL (pg), MySQL (mysql2) and SQLite (node:sqlite),
      schema matching db/*/init.sql, seed-only-when-empty, duplicate
      race -> 409; new express-postgres + express-sqlite presets
      (18 presets). Persistence wiring complete for every backend.

## Wave 3 — Generated-app depth
- [x] Orthogonal ML/DL/MLOps/AI bricks (`ml`, `pytorch`, `mlops`, `ai-rag`) +
      6 linked presets (`ml-pipeline`, `pytorch-starter`, `mlops-platform`,
      `mlops-api`, `ai-rag-api`, `ai-rag-fullstack`) in `v0.3.0`
- [ ] Wave 3B: Existing web-brick runtime fixes (`express+sqlite` URI/chown,
      Compose `${VAR:-default}`, `mongodb`/`postgres` slug consistency,
      `fastapi` startup/Redis handling, `react-vite` 422 errors, `express`
      CORS `403`), capability-based composition, security policy reconciliation,
      and golden snapshots for remaining 15 presets
- [ ] Auth bricks (JWT, session, OAuth), observability, lint/format, docs
- [ ] Generated apps boot + pass own tests in CI for every preset
- [ ] Docker images actually built in CI (compose up smoke test)

## Wave 4 — Lifecycle
- [x] `root-bricks add <brick...>` into an existing generated project
      (orphan detection/`--prune`, secret preservation, conflict exit `4`,
      `--dry-run`, `--diff`, `--json`) in `v0.3.0`
- [ ] `update`/migrate generated projects to newer brick versions
- [ ] Remote git templates decision / policy reconciliation (see `SECURITY.md`)

## Wave 5 — Experience
- [x] `root-bricks explain` (alias `graph`) and `root-bricks schema` JSON
      Schema exporter + post-create wiring summary in `v0.3.0`
- [ ] TUI wizard, shell completions, doctor depth
- [x] GitHub Pages docs site (`docs/site/`) and `llms.txt` / `AGENTS.md`
- [x] Cross-platform CI matrix (Windows/macOS/Linux x Python 3.10–3.13 +
      Tier-2 `generated-apps-real`, publish only on GitHub Release)

## Wave 6 — Hardening + release
- [x] `v0.3.0` release preparation, PyPI Trusted Publishing, cross-platform
      path/LF/UTF-8 hardening
- [ ] Security policy reconciliation (`SECURITY.md` vs hooks / plugins /
      remote templates), `validate --allow-modified`

## Wave 7+ — Keep going
- [ ] New bricks, deeper generated code, ecosystem. Version keeps rising.

## Never
- Silent overwrites, committed secrets, marketing untested combinations
- Merging to main without green cross-platform CI
- Declaring the platform "done" while a wave can still add real value
