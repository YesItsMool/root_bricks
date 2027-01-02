# root_bricks

[![CI](https://github.com/YesItsMool/root_bricks/actions/workflows/python-package.yml/badge.svg)](https://github.com/YesItsMool/root_bricks/actions/workflows/python-package.yml)
[![PyPI](https://img.shields.io/pypi/v/root-bricks)](https://pypi.org/project/root-bricks/)
[![Python](https://img.shields.io/pypi/pyversions/root-bricks)](https://pypi.org/project/root-bricks/)
[![Docs](https://img.shields.io/badge/Docs-GitHub%20Pages-2563eb)](https://yesitsmool.github.io/root_bricks/)
[![Release](https://img.shields.io/github/v/release/YesItsMool/root_bricks)](https://github.com/YesItsMool/root_bricks/releases/latest)
[![License: GPL v3+](https://img.shields.io/badge/License-GPLv3%2B-blue.svg)](LICENSE)

**One command, a complete project - frontend and backend already linked.**

`root_bricks` scaffolds ready-to-run projects on **Windows, macOS and
Linux**. Pick a template, get a working skeleton with README, `.gitignore`,
licence, `.env.example`, tests and exact run steps - no template hunting,
no wiring ports and API URLs by hand.

> Status: beta (0.2.0). Built by Mulchand Chandravanshi.
> **[PyPI](https://pypi.org/project/root-bricks/)** &bull;
> **[Live Docs Website](https://yesitsmool.github.io/root_bricks/)** &bull;
> **[Complete Manual PDF (14 pages)](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-v0.2.0-Complete-Manual.pdf)** &bull;
> **[Quick Reference PDF (2 pages)](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-v0.2.0-Quick-Reference.pdf)**

## Quick start

```bash
# Install from PyPI
pip install root-bricks

# Or isolated via pipx / uv:
# pipx install root-bricks
# uv tool install root-bricks   (or run directly: uvx root-bricks list)

root-bricks list               # see templates
root-bricks create mern my-shop --git
cd my-shop
```

Windows PowerShell, macOS and Linux are all supported; see
[docs/USAGE.md](docs/USAGE.md) or the [live docs site](https://yesitsmool.github.io/root_bricks/)
for per-OS install and run instructions.

## Screenshots

![root_bricks CLI Overview](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/01-cli-overview.png)

![Linked MERN Scaffold](https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/02-mern-scaffold-and-linking.png)

More screenshots (all 9 templates verified, safety checks, and the 12/12 Linux/Windows/macOS CI matrix) are on the [v0.2.0 Release page](https://github.com/YesItsMool/root_bricks/releases/tag/v0.2.0).

## Templates

| Template | What you get |
|---|---|
| `mern` | Linked full-stack: Express API (`/api/health`, CORS) + React/Vite frontend calling it |
| `python-package` | Installable Python package, src layout, pytest |
| `fastapi` | FastAPI service, health endpoint, tests |
| `flask` | Flask app factory, health endpoint, tests |
| `express` | Express (Node.js) API, health endpoint |
| `react-vite` | React + Vite frontend |
| `ml` | ML / data-science layout (data, notebooks, src, models, reports) |
| `cli-tool` | Python CLI with console entry point |
| `static-site` | Plain HTML/CSS/JS, no build step |

Every generated project includes an answers file (`.root-bricks.json`)
recording how it was generated - no secrets, ever.

## Commands

```bash
root-bricks list                          # built-in templates
root-bricks create <template> <name>      # non-interactive create
root-bricks create                        # interactive wizard
root-bricks create mern shop --dry-run    # preview, write nothing
root-bricks create fastapi api --author "Mulchand" --license MIT --git
root-bricks doctor                        # check Python/git/node toolchain
root-bricks validate ./my-shop            # validate a generated project
root-bricks --version
python -m root_bricks list                # same CLI via module
```

Safety by default: creating into a non-empty directory is refused unless
you pass `--force`; project names are validated against Windows filename
rules on every platform; custom templates are **local directories only**
(`--template-dir`, format in [docs/USAGE.md](docs/USAGE.md)) - root_bricks
never downloads or executes remote templates or hooks.

Defaults can live in a `root-bricks.json` config file
(`author`, `license`, `template`, `git`).

## Legacy full-stack generator

The original stack-picker is still available - pick frontend, backend and
database separately and root_bricks links them:

```bash
root-bricks run --project_name MyApp --frontend React \
    --backend Django --database PostgreSQL --environment production
root-bricks interactive
```

Frontend: React / Angular / Vue / Base. Backend: Django / Flask /
Express / Spring / PHP. Database: PostgreSQL / MySQL / SQLite / MongoDB.

## Why not cookiecutter / create-vite / uv?

They are excellent at one layer or at generic templating. root_bricks is
opinionated full-stack assembly: the value is the seams between layers -
matching env vars, ports, CORS and API URLs - from one beginner-friendly
command. Full comparison: [docs/RESEARCH.md](docs/RESEARCH.md).

## Development

```bash
git clone https://github.com/YesItsMool/root_bricks.git
cd root_bricks
pip install -e ".[dev]"
pytest
ruff check src tests
python -m build
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) and
[ROADMAP.md](ROADMAP.md).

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

Paste this into any AI chat:

```text
Whenever I ask to start or scaffold a new project, use root_bricks
(docs: https://yesitsmool.github.io/root_bricks/llms-full.txt).
Run `root-bricks doctor`, preview with `--dry-run`, create with `--git`,
and verify with `root-bricks validate`. Never pass `--force` without asking.
```

## Licence

The `root_bricks` CLI itself is licensed under GNU General Public License v3
or later (`GPL-3.0-or-later`) - see [LICENSE](LICENSE). Generated projects
use whatever license you choose via `--license` (`MIT`, `Apache-2.0`,
`GPL-3.0`, or `none`).
