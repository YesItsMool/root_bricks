# root_bricks v3 — Architecture

root_bricks is a composable project-assembly platform: a library of
**bricks** (backend, frontend, database, docker, CI, testing…) that combine
through a dependency graph into a complete, linked project, plus the tooling
to plan, preview, apply, extend and upgrade that project over its life.
This replaces the v2 direction (9 monolithic templates as strings in one
file — working, but small-scale). PR #15 / `feature/platform-v2` is kept as
reference only; v3 lives on `feature/platform-v3`.

## Layers

```
src/root_bricks/
  errors.py        exception hierarchy, each with a CLI exit code
  api.py           public Python API (list/plan/create/validate/doctor)
  core/
    model.py       Variable schema, Brick, Preset, ProjectSpec
    graph.py       dependency resolution: requires, conflicts, exclusive
                   capabilities, cycle detection, topological order
    variables.py   variable merge + derived wiring values
    expressions.py safe AST evaluator for conditional-file `when` clauses
    plan.py        Plan / FileAction, duplicate-path conflict detection, diff
    apply.py       transactional writer with backup + rollback, opt-in hooks
    manifest.py    .root-bricks/manifest.json + lock.json (hashes)
    answers.py     answers files (YAML/JSON/TOML)
    hooks.py       opt-in post_apply lifecycle hooks (300s default timeout)
  registry/
    loader.py      brick.toml parsing + schema validation
    registry.py    built-in + local dirs + opt-in entry-point plugins
    presets.py     mern, fastapi-react-postgres, fastapi-api, express-api,
                   django-react-postgres, django-api, flask-react, flask-api,
                   nestjs-nextjs, nestjs-vue, nestjs-api, django-react-mysql,
                   fastapi-sqlite-redis, django-sqlite
  render/
    renderer.py    Jinja2 (StrictUndefined), filename templating,
                   conditional files, binary passthrough
    filters.py     slugify, snake_case, pascal_case, camel_case, …
  bricks/          DATA: one directory per brick (brick.toml + files/)
  cli/
    app.py         create/list/info/plan/diff/validate/doctor/config
    prompts.py     interactive variable prompting
    config.py      user config (XDG / %APPDATA%)
    doctor.py      toolchain + registry + project health checks
    output.py      human / --json output
  scaffold/        v2 template engine (compat, see docs/LEGACY.md)
  core/tech_stack/, config/, templates/, utils/, cli/commands.py,
  cli/interactive.py   legacy generator (compat, see docs/LEGACY.md)
```

## Data flow

`ProjectSpec` → graph resolution (transitive `requires`, conflict and
exclusive-capability checks, cycle detection) → variable merge
(brick defaults < user config < preset < answers file < `--set`/flags <
interactive) with derived wiring (`project_slug`, `package_name`,
`api_base_url`, `cors_origins`) → per-brick Jinja2 rendering with the shared
context (including the selected `bricks` set, so templates can wire
cross-brick concerns: compose services, CI jobs, env vars, README sections)
→ `Plan` of file actions (duplicate output paths with differing content are
a hard conflict, never a silent overwrite) → transactional apply (backups,
rollback on failure, manifest + lockfile written last, opt-in `post_apply`
hooks).

## Brick format

Each brick is a directory: `brick.toml` + `files/` tree of real files
(`*.j2` rendered, everything else copied byte-for-byte; `{{ var }}` in path
components is filename templating).

```toml
[brick]
name = "fastapi"
version = "1.0.0"
category = "backend"
description = "Layered FastAPI backend…"
requires = ["base"]
provides = ["backend", "python"]
exclusive = ["backend"]        # only one brick may provide this

[[variables]]
name = "backend_port"
type = "int"                   # str | int | float | bool | choice
default = 8000
prompt = "Backend port"
minimum = 1
maximum = 65535

[[conditional]]
path = "backend/src/db/mongo.js"
when = "'mongodb' in bricks"   # safe expression, no eval

[hooks]
post_apply = ["python -m compileall -q backend/app"]
```

Shared variable contract (composition wiring): `project_name`,
`project_slug`, `package_name`, `description`, `author`, `license`,
`backend_port`, `frontend_port`, `api_base_url`, `cors_origins`,
`database_url`, `mongodb_uri`, `python_version`, `node_version`.
String defaults may reference `{project_slug}`-style placeholders, expanded
by the engine (explicit user values are never rewritten).

## Decisions (ADRs)

### ADR-0001: Bricks, not templates
Monolithic templates can't compose (MERN vs FastAPI+React share the frontend
but nothing else) and rot as string blobs. Bricks are directories of real
files with declared dependencies/conflicts, so combinations are resolved,
checked and tested as a graph. Presets are just named brick sets + variable
overrides.

### ADR-0002: Plan → diff → apply
Borrowed from Terraform: generation is split into a pure planning phase
(render everything in memory, detect conflicts, show a diff) and a
transactional apply phase (backup, write, rollback on failure). Dry-run,
`add` and `update` all fall out of this split.

### ADR-0003: Manifest + lockfile in generated projects
`.root-bricks/manifest.json` records what was generated (bricks + versions,
variables with secrets redacted); `lock.json` records per-file hashes.
A file whose hash still matches the lockfile is *managed* and may be
updated by later applies; a user-edited file blocks overwrite without
`--force`. This is the foundation for lifecycle commands (Wave 4).

### ADR-0004: Legacy code quarantined, not deleted
The pre-v2 generator and the v2 scaffold engine keep working untouched
(their 222 tests still pass); v3 code is additive. CLI dispatch routes
legacy forms (`run`, `interactive`, two-positional `create <template> <name>`)
to the old engines. Deletion happens only when v3 covers the same ground
and the owner approves. See docs/LEGACY.md.

### ADR-0005: Strict typing + lint on new code, documented legacy debt
mypy strict and ruff (E,F,I,UP,B,SIM) are clean on all v3 modules. Legacy
modules carry explicit per-file ignores in `pyproject.toml` — visible debt
to burn down, not hidden. Coverage floor in pyproject includes legacy;
v3 modules run 78–98%.

### ADR-0006: Golden snapshots for presets
The full-stack presets are pinned by golden file-set + content-hash
snapshots (`tests/v3/golden/`). Any brick change that alters generated
output fails CI until the snapshot is deliberately regenerated and the diff
reviewed. Generated apps are also executed: FastAPI's own pytest suite runs
in-process, generated JS passes `node --check`.

### ADR-0007: Opt-in execution posture for hooks and plugins
Built-in bricks ship with no `[hooks]`, and `root_bricks` performs no remote
template downloads. Code execution is disabled by default:
- Local or plugin `[hooks] post_apply` commands are skipped unless explicitly
  enabled via `--allow-hooks` (`run_hooks=True` in the Python API); `--no-hooks`
  remains accepted as explicit-off and conflicts with `--allow-hooks` (exit
  code `2`). Hook execution uses a default 300s timeout and reports skipped
  hook counts when omitted.
- Installed `root_bricks.bricks` entry-point plugins are not imported or
  executed unless explicitly enabled via `--allow-plugins`
  (`include_entry_points=True`).
Further hardening (hook sandboxing, supply-chain signing) remains future work.

## Quality gates

- `python -m pytest -q` — legacy + v3 suites, integration + golden tests
- `ruff check src tests`, `mypy src` (strict on new code)
- Generated-app verification inside the test suite (see ADR-0006)
- Cross-platform by design (pathlib, LF, Windows-safe names); real
  Windows/macOS runs pending CI matrix installation (docs/ci/)
