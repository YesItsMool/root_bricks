# Contributing to root_bricks

Thanks for helping build root_bricks.

## Setup (Windows / macOS / Linux)

```bash
git clone https://github.com/YesItsMool/root_bricks.git
cd root_bricks
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -e ".[dev]"
```

## Before you push

```bash
pytest
ruff check src tests
python -m build
```

Rules that keep root_bricks trustworthy:

1. **Cross-platform or it does not ship.** Use `pathlib`, never hardcode
   `/` or `\\` separators, never assume a POSIX shell. Validate names
   against Windows rules.
2. **Templates must run.** A new/changed template needs a smoke test in
   `tests/test_scaffold.py` proving the generated project validates.
3. **No silent overwrites, no secrets.** Generated files use
   `.env.example` placeholders only.
4. **No remote templates/hooks.** Custom templates are local directories.
5. **Tests are not weakened to go green.** Fix the code, or explain in
   the PR why an assertion was wrong.

## Adding a template

Add it to `src/root_bricks/scaffold/templates.py` (minimal-but-real:
README, .gitignore, runnable entry point, smoke test), extend the
template list test, and document it in README + docs/USAGE.md.
