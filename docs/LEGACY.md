# Legacy code quarantine

root_bricks has three generations of engine. Only v3 is actively developed;
the older two are kept working, tested, and clearly fenced off — not
silently broken, not quietly deleted.

| Generation | Code | Entry points | Status |
|---|---|---|---|
| v1 legacy generator | `core/tech_stack/`, `core/project_generator.py`, `config/`, `templates/`, `utils/`, `cli/commands.py`, `cli/interactive.py`, `root_bricks.py` | `root-bricks run …`, `root-bricks interactive`, `--project_name …` | Frozen. Bugfixes only. |
| v2 scaffold engine | `scaffold/` (engine + 9 templates) | `root-bricks create <template> <name>`, `init`/`new` aliases, legacy section of `list` | Frozen. Superseded by bricks. |
| v3 bricks platform | `core/` (model/graph/plan/apply/…), `registry/`, `render/`, `bricks/`, `cli/app.py`, `api.py` | `create --preset/--brick`, `plan`, `diff`, `info`, `config`, … | Active development (wave plan in ROADMAP.md). |

Rules:
- Legacy tests (222) must keep passing; v3 changes are additive.
- Legacy lint/type debt is declared via per-file ignores in
  `pyproject.toml`, never hidden by weakening rules for new code.
- A legacy path is removed only when v3 covers the same use case, a
  migration note exists, and the owner approves the deletion.
