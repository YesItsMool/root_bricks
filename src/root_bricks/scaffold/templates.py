"""Built-in project templates for root_bricks.

Each template is a mapping of relative POSIX-style paths to file contents.
Tokens replaced at generation time:

``__PROJECT_NAME__``, ``__PACKAGE_NAME__``, ``__AUTHOR__``,
``__LICENSE__``, ``__YEAR__``, ``__DESCRIPTION__``.

Templates are deliberately minimal-but-real: every generated project has a
README, a ``.gitignore``, a licence file (unless ``--license none``) and at
least one runnable entry point plus a smoke test or check script.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Template:
    """A built-in (or custom) project template."""

    name: str
    description: str
    files: dict[str, str] = field(default_factory=dict)
    notes: tuple[str, ...] = ()


_GITIGNORE_PY = """__pycache__/
*.py[cod]
.venv/
venv/
.env
dist/
build/
*.egg-info/
.pytest_cache/
.coverage
htmlcov/
.idea/
.vscode/
.DS_Store
"""

_GITIGNORE_NODE = """node_modules/
dist/
.env
*.log
.DS_Store
.idea/
.vscode/
coverage/
"""

_README = """# __PROJECT_NAME__

__DESCRIPTION__

Generated with [root_bricks](https://github.com/YesItsMool/root_bricks)
using the `__TEMPLATE__` template.

## Licence

__LICENSE__ — see [LICENSE](LICENSE).
"""

_ENV_EXAMPLE = """# Copy to .env and fill in real values. Never commit .env.
PORT=8000
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=change-me
"""

_PYTHON_PACKAGE = {
    "README.md": _README + """
## Install (development)

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```python
from __PACKAGE_NAME__ import greet

print(greet("world"))
```

## Test

```bash
pytest
```
""",
    ".gitignore": _GITIGNORE_PY,
    "pyproject.toml": """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "__PROJECT_NAME__"
version = "0.1.0"
description = "__DESCRIPTION__"
readme = "README.md"
requires-python = ">=3.10"
authors = [{name = "__AUTHOR__"}]
dependencies = []

[project.optional-dependencies]
dev = ["pytest"]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
""",
    "src/__PACKAGE_NAME__/__init__.py": '''"""__PROJECT_NAME__ package."""

__version__ = "0.1.0"
__all__ = ["greet", "__version__"]


def greet(name: str) -> str:
    """Return a friendly greeting."""
    return f"Hello, {name}!"
''',
    "tests/test_smoke.py": '''from __PACKAGE_NAME__ import greet


def test_greet():
    assert greet("world") == "Hello, world!"
''',
}

_FASTAPI = {
    "README.md": _README + """
## Run

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs

## Test

```bash
pip install pytest httpx
pytest
```
""",
    ".gitignore": _GITIGNORE_PY,
    ".env.example": _ENV_EXAMPLE,
    "requirements.txt": "fastapi>=0.110\nuvicorn[standard]>=0.29\n",
    "app/__init__.py": "",
    "app/main.py": '''"""__PROJECT_NAME__ FastAPI application."""

import os

from fastapi import FastAPI

app = FastAPI(title="__PROJECT_NAME__")


@app.get("/")
def root() -> dict[str, str]:
    """Root endpoint."""
    return {"service": "__PROJECT_NAME__", "status": "ok"}


@app.get("/health")
def health() -> dict[str, str]:
    """Health check used by load balancers and smoke tests."""
    return {"status": "healthy", "port": os.getenv("PORT", "8000")}
''',
    "tests/test_smoke.py": '''from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
''',
}

_FLASK = {
    "README.md": _README + """
## Run

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -r requirements.txt
python -m app
```

Then open http://127.0.0.1:5000

## Test

```bash
pip install pytest
pytest
```
""",
    ".gitignore": _GITIGNORE_PY,
    ".env.example": _ENV_EXAMPLE.replace("PORT=8000", "PORT=5000"),
    "requirements.txt": "flask>=3.0\n",
    "app/__init__.py": '''"""__PROJECT_NAME__ Flask application factory."""

import os

from flask import Flask, jsonify


def create_app() -> Flask:
    """Create and configure the Flask app."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-me")

    @app.get("/")
    def root():
        return jsonify(service="__PROJECT_NAME__", status="ok")

    @app.get("/health")
    def health():
        return jsonify(status="healthy")

    return app
''',
    "app/__main__.py": '''"""Run the development server: python -m app."""

import os

from app import create_app

if __name__ == "__main__":
    create_app().run(port=int(os.getenv("PORT", "5000")), debug=True)
''',
    "tests/test_smoke.py": '''from app import create_app


def test_health():
    client = create_app().test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"
''',
}

_EXPRESS = {
    "README.md": _README + """
## Run

```bash
npm install
cp .env.example .env   # Windows: copy .env.example .env
npm start
```

Then open http://127.0.0.1:3000/health

## Test

```bash
npm test
```
""",
    ".gitignore": _GITIGNORE_NODE,
    ".env.example": "PORT=3000\nDATABASE_URL=\nSECRET_KEY=change-me\n",
    "package.json": """{
  "name": "__PROJECT_NAME__",
  "version": "0.1.0",
  "description": "__DESCRIPTION__",
  "private": true,
  "type": "commonjs",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "dev": "node --watch src/index.js",
    "test": "node --test"
  },
  "dependencies": {
    "express": "^4.19.2"
  },
  "engines": {
    "node": ">=18"
  }
}
""",
    "src/app.js": '''const express = require("express");

const app = express();
app.use(express.json());

app.get("/", (req, res) => {
  res.json({ service: "__PROJECT_NAME__", status: "ok" });
});

app.get("/health", (req, res) => {
  res.json({ status: "healthy" });
});

module.exports = app;
''',
    "src/index.js": '''const app = require("./app");

const port = process.env.PORT || 3000;
app.listen(port, () => {
  console.log(`__PROJECT_NAME__ listening on http://127.0.0.1:${port}`);
});
''',
    "test/smoke.test.js": '''const test = require("node:test");
const assert = require("node:assert");
const app = require("../src/app");

test("app exports an express instance", () => {
  assert.strictEqual(typeof app, "function");
});
''',
}

_REACT_VITE = {
    "README.md": _README + """
## Run

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
npm run preview
```
""",
    ".gitignore": _GITIGNORE_NODE,
    ".env.example": "VITE_API_URL=http://127.0.0.1:8000\n",
    "package.json": """{
  "name": "__PROJECT_NAME__",
  "version": "0.1.0",
  "description": "__DESCRIPTION__",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^5.4.0"
  },
  "engines": {
    "node": ">=18"
  }
}
""",
    "index.html": """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>__PROJECT_NAME__</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
""",
    "vite.config.js": """import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
""",
    "src/main.jsx": """import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./index.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
""",
    "src/App.jsx": """export default function App() {
  const apiUrl = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
  return (
    <main>
      <h1>__PROJECT_NAME__</h1>
      <p>__DESCRIPTION__</p>
      <p>API: {apiUrl}</p>
    </main>
  );
}
""",
    "src/index.css": """body {
  font-family: system-ui, sans-serif;
  margin: 2rem;
  line-height: 1.5;
}
""",
}

_MERN = {
    "README.md": _README + """
Full-stack MERN skeleton with the frontend and backend **linked**:
the backend serves `/api/health`, the frontend reads `VITE_API_URL`
(see `frontend/.env.example`) and calls it.

## Run backend

```bash
cd backend
npm install
cp .env.example .env   # Windows: copy .env.example .env
npm run dev            # http://127.0.0.1:5000/api/health
```

## Run frontend (second terminal)

```bash
cd frontend
npm install
cp .env.example .env   # Windows: copy .env.example .env
npm run dev            # http://127.0.0.1:5173
```
""",
    ".gitignore": _GITIGNORE_NODE,
    "backend/package.json": """{
  "name": "__PROJECT_NAME__-backend",
  "version": "0.1.0",
  "private": true,
  "type": "commonjs",
  "main": "src/index.js",
  "scripts": {
    "start": "node src/index.js",
    "dev": "node --watch src/index.js",
    "test": "node --test"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "express": "^4.19.2",
    "mongoose": "^8.5.0"
  },
  "engines": { "node": ">=18" }
}
""",
    "backend/.env.example": "PORT=5000\nMONGO_URI=mongodb://127.0.0.1:27017/__PACKAGE_NAME__\nCLIENT_URL=http://127.0.0.1:5173\n",
    "backend/src/app.js": '''const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors({ origin: process.env.CLIENT_URL || "http://127.0.0.1:5173" }));
app.use(express.json());

app.get("/api/health", (req, res) => {
  res.json({ service: "__PROJECT_NAME__-backend", status: "healthy" });
});

module.exports = app;
''',
    "backend/src/index.js": '''const app = require("./app");

const port = process.env.PORT || 5000;
app.listen(port, () => {
  console.log(`API listening on http://127.0.0.1:${port}`);
});
''',
    "backend/test/smoke.test.js": '''const test = require("node:test");
const assert = require("node:assert");
const app = require("../src/app");

test("backend app exports an express instance", () => {
  assert.strictEqual(typeof app, "function");
});
''',
    "frontend/package.json": """{
  "name": "__PROJECT_NAME__-frontend",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^5.4.0"
  },
  "engines": { "node": ">=18" }
}
""",
    "frontend/.env.example": "VITE_API_URL=http://127.0.0.1:5000\n",
    "frontend/index.html": """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>__PROJECT_NAME__</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
""",
    "frontend/vite.config.js": """import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
""",
    "frontend/src/main.jsx": """import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
""",
    "frontend/src/App.jsx": """import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

export default function App() {
  const [status, setStatus] = useState("checking…");

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((r) => r.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("backend unreachable — start it first"));
  }, []);

  return (
    <main>
      <h1>__PROJECT_NAME__</h1>
      <p>Backend status: {status}</p>
    </main>
  );
}
""",
}

_ML = {
    "README.md": _README + """
## Layout

- `data/raw/` — original data, never edited by hand (git-ignored)
- `data/processed/` — cleaned data produced by scripts
- `notebooks/` — exploration
- `src/__PACKAGE_NAME__/` — reusable code (features, training)
- `models/` — trained artefacts (git-ignored)
- `reports/` — figures and summaries

## Setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -r requirements.txt
python -m __PACKAGE_NAME__.train --help
```
""",
    ".gitignore": _GITIGNORE_PY + (
        "data/raw/*\nmodels/*\n!data/raw/.gitkeep\n"
        "!models/.gitkeep\n.ipynb_checkpoints/\n"
    ),
    "requirements.txt": (
        "numpy>=1.26\npandas>=2.2\nscikit-learn>=1.5\n"
        "matplotlib>=3.9\njupyter>=1.0\n"
    ),
    "data/raw/.gitkeep": "",
    "data/processed/.gitkeep": "",
    "models/.gitkeep": "",
    "notebooks/.gitkeep": "",
    "reports/.gitkeep": "",
    "src/__PACKAGE_NAME__/__init__.py": '"""__PROJECT_NAME__ ML package."""\n',
    "src/__PACKAGE_NAME__/features.py": '''"""Feature helpers."""


def feature_names() -> list[str]:
    """Return the model's input feature names (edit for your data)."""
    return ["feature_1", "feature_2"]
''',
    "src/__PACKAGE_NAME__/train.py": '''"""Training entry point.

Run: python -m __PACKAGE_NAME__.train
"""

import argparse


def main() -> None:
    """Parse arguments and (placeholder) train the model."""
    parser = argparse.ArgumentParser(description="Train __PROJECT_NAME__ model")
    parser.add_argument("--data", default="data/raw/train.csv")
    parser.add_argument("--out", default="models/model.joblib")
    args = parser.parse_args()
    print(f"TODO: train on {args.data} and save to {args.out}")


if __name__ == "__main__":
    main()
''',
    "tests/test_smoke.py": '''from __PACKAGE_NAME__.features import feature_names


def test_feature_names_non_empty():
    assert feature_names()
''',
    "pyproject.toml": """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "__PROJECT_NAME__"
version = "0.1.0"
description = "__DESCRIPTION__"
requires-python = ">=3.10"
authors = [{name = "__AUTHOR__"}]
dependencies = []

[tool.setuptools]
package-dir = {"" = "src"}

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
""",
}

_CLI = {
    "README.md": _README + """
## Install and run

```bash
pip install -e .
__PROJECT_NAME__ --help
__PROJECT_NAME__ greet world
python -m __PACKAGE_NAME__ greet world
```

## Test

```bash
pip install pytest
pytest
```
""",
    ".gitignore": _GITIGNORE_PY,
    "pyproject.toml": """[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "__PROJECT_NAME__"
version = "0.1.0"
description = "__DESCRIPTION__"
readme = "README.md"
requires-python = ">=3.10"
authors = [{name = "__AUTHOR__"}]
dependencies = []

[project.scripts]
__PROJECT_NAME__ = "__PACKAGE_NAME__.cli:main"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
""",
    "src/__PACKAGE_NAME__/__init__.py": (
        '"""__PROJECT_NAME__ CLI package."""\n\n__version__ = "0.1.0"\n'
    ),
    "src/__PACKAGE_NAME__/cli.py": '''"""Command-line interface for __PROJECT_NAME__."""

import argparse
import sys


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(prog="__PROJECT_NAME__")
    sub = parser.add_subparsers(dest="command")
    greet = sub.add_parser("greet", help="Greet someone")
    greet.add_argument("name", nargs="?", default="world")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point; returns a process exit code."""
    args = build_parser().parse_args(argv)
    if args.command == "greet":
        print(f"Hello, {args.name}!")
        return 0
    build_parser().print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
    "src/__PACKAGE_NAME__/__main__.py": '''"""Allow python -m __PACKAGE_NAME__."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
''',
    "tests/test_cli.py": '''from __PACKAGE_NAME__.cli import main


def test_greet(capsys):
    assert main(["greet", "brick"]) == 0
    assert "Hello, brick!" in capsys.readouterr().out
''',
}

_STATIC = {
    "README.md": _README + """
## Run locally

```bash
python -m http.server 8000
```

Then open http://127.0.0.1:8000 — no build step needed.
""",
    ".gitignore": ".DS_Store\n.idea/\n.vscode/\n",
    "index.html": """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>__PROJECT_NAME__</title>
    <link rel="stylesheet" href="css/style.css" />
  </head>
  <body>
    <main>
      <h1>__PROJECT_NAME__</h1>
      <p>__DESCRIPTION__</p>
    </main>
    <script src="js/main.js"></script>
  </body>
</html>
""",
    "css/style.css": """body {
  font-family: system-ui, sans-serif;
  margin: 2rem;
  line-height: 1.6;
}
""",
    "js/main.js": 'console.log("__PROJECT_NAME__ loaded");\n',
}

BUILTIN_TEMPLATES: dict[str, Template] = {
    t.name: t
    for t in [
        Template("python-package", "Installable Python package (src layout)",
                 _PYTHON_PACKAGE,
                 ("pip install -e .[dev]", "pytest")),
        Template("fastapi", "FastAPI service with health endpoint and tests", _FASTAPI,
                 ("pip install -r requirements.txt", "uvicorn app.main:app --reload")),
        Template("flask", "Flask app factory with health endpoint and tests", _FLASK,
                 ("pip install -r requirements.txt", "python -m app")),
        Template("express", "Express (Node.js) API with health endpoint", _EXPRESS,
                 ("npm install", "npm start")),
        Template("react-vite", "React + Vite frontend", _REACT_VITE,
                 ("npm install", "npm run dev")),
        Template("mern", "Linked MERN full-stack: Express API + React frontend", _MERN,
                 ("cd backend && npm install && npm run dev",
                  "cd frontend && npm install && npm run dev")),
        Template("ml", "ML / data-science project layout", _ML,
                 ("pip install -r requirements.txt",)),
        Template("cli-tool", "Python command-line tool with entry point", _CLI,
                 ("pip install -e .", "__PROJECT_NAME__ --help")),
        Template("static-site", "Plain HTML/CSS/JS site, no build step", _STATIC,
                 ("python -m http.server 8000",)),
    ]
}

LICENSES: dict[str, str] = {
    "MIT": """MIT License

Copyright (c) __YEAR__ __AUTHOR__

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""",
    "Apache-2.0": """Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

Copyright __YEAR__ __AUTHOR__

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
""",
    "GPL-3.0": """GNU GENERAL PUBLIC LICENSE
Version 3, 29 June 2007

Copyright (C) __YEAR__ __AUTHOR__

This program is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the Free
Software Foundation, version 3 of the License.

This program is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.
""",
}
