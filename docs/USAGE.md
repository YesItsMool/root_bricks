# root_bricks usage

## Install

Requires Python 3.10+ on Windows, macOS or Linux. Download the latest
release wheel from
[GitHub Releases](https://github.com/YesItsMool/root_bricks/releases/latest)
or install directly:

### Windows (PowerShell)

```powershell
py -m pip install --user https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-0.2.0-py3-none-any.whl
root-bricks --version
root-bricks doctor
```

If `root-bricks` is not found, your Scripts folder is not on PATH;
`py -m root_bricks list` always works.

### macOS

```bash
python3 -m pip install --user https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-0.2.0-py3-none-any.whl
# or, isolated: brew install pipx && pipx install git+https://github.com/YesItsMool/root_bricks.git@v0.2.0
root-bricks doctor
```

### Linux

```bash
python3 -m pip install --user https://github.com/YesItsMool/root_bricks/releases/download/v0.2.0/root_bricks-0.2.0-py3-none-any.whl
# or: pipx install git+https://github.com/YesItsMool/root_bricks.git@v0.2.0
root-bricks doctor
```

## Create a project

```bash
root-bricks list
root-bricks create mern my-shop --git --author "Your Name"
root-bricks create fastapi my-api --license Apache-2.0
root-bricks create python-package my-lib --dry-run   # preview only
root-bricks create                                   # interactive wizard
```

Options: `-o/--output <parent-dir>`, `--description`, `--license
MIT|Apache-2.0|GPL-3.0|none`, `--force` (overwrite template files in an
existing directory; without it, non-empty directories are refused),
`--git` (run `git init` if git is installed).

### Per-template first run

| Template | First run |
|---|---|
| mern | `cd backend && npm install && npm run dev`, then `cd frontend && npm install && npm run dev` |
| python-package | `pip install -e ".[dev]" && pytest` |
| fastapi | `pip install -r requirements.txt && uvicorn app.main:app --reload` |
| flask | `pip install -r requirements.txt && python -m app` |
| express | `npm install && npm start` |
| react-vite | `npm install && npm run dev` |
| ml | `pip install -r requirements.txt` |
| cli-tool | `pip install -e . && <name> greet world` |
| static-site | `python -m http.server 8000` |

Copy `.env.example` to `.env` where present (`copy` on Windows, `cp`
elsewhere) and fill in real values. Never commit `.env`.

## Config defaults

Create `root-bricks.json` in your project parent or home directory:

```json
{"author": "Your Name", "license": "MIT", "template": "mern", "git": true}
```

Or pass `--config path/to/file.json` (`.toml` also works on Python 3.11+).

## Custom templates (local only)

```
my-template/
  template.json   {"name": "mine", "description": "My template"}
  files/          copied into the new project
```

Inside `files/`, these tokens are replaced in paths and contents:
`__PROJECT_NAME__`, `__PACKAGE_NAME__`, `__AUTHOR__`, `__LICENSE__`,
`__YEAR__`, `__DESCRIPTION__`, `__TEMPLATE__`.

```bash
root-bricks create ignored-name my-app --template-dir ./my-template
```

root_bricks never downloads templates or runs hooks - by design.

## Validate and doctor

```bash
root-bricks validate ./my-shop   # README/.gitignore/JSON/Python checks
root-bricks doctor               # Python, git, node, npm, writability
```

## FAQ / troubleshooting

**`root-bricks: command not found`** - use `python -m root_bricks ...`
(`py -m root_bricks ...` on Windows), or add your Python Scripts/bin
folder to PATH, or install with pipx.

**"already exists and is not empty"** - pick another name, or pass
`--force` to overwrite only the template's files.

**Invalid project name** - names must be Windows-safe everywhere: no
`< > : " / \\ | ? *`, no reserved names like `CON`/`NUL`, no trailing
dot/space.

**Node templates fail to start** - run `root-bricks doctor`; node/npm
must be installed for express/react-vite/mern. Python templates need
only Python.

**Legacy generator** - `root-bricks run --project_name ... --frontend
React --backend Django --database PostgreSQL` and
`root-bricks interactive` still work as before.
