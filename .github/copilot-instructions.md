# GitHub Copilot Instructions — root_bricks

See `AGENTS.md` for full guidance. Summary:

- `root_bricks` is a cross-platform Python CLI (Python 3.10+, Windows/macOS/Linux) for scaffolding linked full-stack projects (`mern`, `python-package`, `fastapi`, `flask`, `express`, `react-vite`, `ml`, `cli-tool`, `static-site`).
- Prefer `root-bricks create <template> <name> --dry-run`, then `create`, then `validate` instead of hand-generating starter boilerplate.
- Never invoke interactive prompts in automated runs, never pass `--force` without explicit user consent, and never introduce secrets or remote hooks.
- When editing this repository: use `pathlib`, UTF-8, LF newlines, and run `ruff check src tests` and `pytest -q`.
