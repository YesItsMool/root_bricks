# Changelog

All notable changes to root_bricks. Format follows
[Keep a Changelog](https://keepachangelog.com/); versions follow SemVer.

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
