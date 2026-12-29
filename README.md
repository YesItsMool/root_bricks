# root_bricks

A Python package to initialise a full-stack project directory — frontend,
backend and database scaffolding, environment setup, logging and error
handling — from one command.

> Status: alpha (0.1.0). Built by Mulchand Chandravanshi. APIs may change.

## What it generates

Pick a frontend, a backend and a database, and `root_bricks` creates the
project structure and renders starter templates (Jinja2) for that stack:

| Layer    | Options                          |
|----------|----------------------------------|
| Frontend | React, Angular, Vue, Base (HTML/CSS/JS) |
| Backend  | Django, Flask, Express, Spring, PHP    |
| Database | PostgreSQL, MySQL, SQLite, MongoDB     |

Common files (README, Dockerfile, docker-compose, Makefile, LICENSE,
`.gitignore`, `.env` template) are generated for every project, and the
frontend/backend are linked with matching configuration.

## Install

```bash
git clone https://github.com/YesItsMool/root_bricks.git
cd root_bricks
pip install -e .
```

Requires Python 3.9+. Runtime dependency: Jinja2.

## Usage

Non-interactive, all options on the command line:

```bash
root-bricks run --project_name MyApp --frontend React \
    --backend Django --database PostgreSQL --environment production
```

Or start the interactive wizard and answer the prompts:

```bash
root-bricks interactive
```

`--environment` accepts `development` (default) or `production`.

## Development

```bash
pip install -e ".[dev]"
pytest
```

The test suite covers the per-stack setup modules, template rendering,
file operations, environment setup and the CLI. CI runs the suite on
Python 3.9–3.12 for every push and pull request.

## Project layout

```
src/root_bricks/
├── cli/            # command-line interface (run + interactive)
├── config/         # stack configuration notes and defaults
├── core/           # project generator + per-stack setup modules
│   └── tech_stack/ # frontend / backend / database setup
├── templates/      # Jinja2 templates rendered into new projects
└── utils/          # file ops, template renderer, env setup, logging
tests/              # pytest suite mirroring the modules above
```

## License

GNU General Public License v3 — see [LICENSE](LICENSE).

## Credits

Originally scaffolded with Cookiecutter and the
`audreyr/cookiecutter-pypackage` template.
