# CI/CD setup

The active GitHub Actions workflow lives at
`.github/workflows/python-package.yml`.

## What it does

- **Push (`main`, `feature/**`), Pull Requests (`main`), manual dispatch, and published Releases**:
  - Runs `ruff check src tests`, `pytest -q`, a CLI + 9-template scaffold/validate smoke test, `python -m build` + `twine check dist/*`, and a clean-venv wheel install test across **Linux (`ubuntu-latest`), Windows (`windows-latest`), and macOS (`macos-latest`)** on **Python 3.10, 3.11, 3.12, and 3.13**.
  - Uploads the built `dist/` artifacts from `ubuntu-latest` / Python 3.12.
- **Published GitHub Releases**:
  - Builds and attaches verified `.tar.gz` (sdist) and `.whl` (wheel) assets directly to the GitHub Release.
  - **Never publishes to PyPI on plain pushes to `main`.**

## Enabling PyPI Trusted Publishing (optional, one-time)

1. On [PyPI](https://pypi.org/manage/account/publishing/), add a **Trusted Publisher** for:
   - Repository: `YesItsMool/root_bricks`
   - Workflow name: `python-package.yml`
   - Environment: `pypi`
2. On GitHub (`Settings → Environments`), create an environment named `pypi`.
3. On GitHub (`Settings → Secrets and variables → Actions → Variables`), set:
   - `ENABLE_PYPI_PUBLISH` = `true`

After that, every published GitHub Release will automatically publish the verified package to PyPI using OIDC (no stored token needed).
