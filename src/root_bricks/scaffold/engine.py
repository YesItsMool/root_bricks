"""Cross-platform scaffolding engine for root_bricks.

Everything here uses :mod:`pathlib`; no POSIX shell assumptions, so the
same code path runs on Windows, macOS and Linux. Files are written with
``\\n`` newlines and UTF-8 encoding on every platform.
"""

from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from subprocess import run as _subprocess_run

from .templates import BUILTIN_TEMPLATES, LICENSES, Template

_WINDOWS_RESERVED = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
_INVALID_CHARS = set('<>:"/\\|?*')
_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class ScaffoldError(Exception):
    """Raised when a project cannot be scaffolded safely."""


@dataclass
class CreateResult:
    """Outcome of :func:`create_project`."""

    root: Path
    template: str
    files: list[Path] = field(default_factory=list)
    dry_run: bool = False
    notes: list[str] = field(default_factory=list)


def validate_project_name(name: str) -> str:
    """Validate a project name, including Windows filename rules.

    Returns the name unchanged; raises :class:`ScaffoldError` with a
    helpful message otherwise.
    """
    if not name or not name.strip():
        raise ScaffoldError("Project name cannot be empty.")
    if name != name.strip() or name.endswith((".", " ")):
        raise ScaffoldError(
            f"Invalid project name {name!r}: no leading/trailing spaces or dots "
            "(Windows strips them)."
        )
    bad = sorted(_INVALID_CHARS & set(name))
    if bad:
        raise ScaffoldError(
            f"Invalid project name {name!r}: character(s) {' '.join(bad)} "
            "are not allowed in file names on Windows."
        )
    if name.split(".")[0].upper() in _WINDOWS_RESERVED:
        raise ScaffoldError(
            f"Invalid project name {name!r}: it is a reserved Windows device name."
        )
    if not _NAME_RE.match(name):
        raise ScaffoldError(
            f"Invalid project name {name!r}: use letters, digits, '-', '_' or '.', "
            "starting with a letter or digit."
        )
    return name


def package_name(project_name: str) -> str:
    """Derive a valid Python/JS identifier from a project name."""
    pkg = re.sub(r"[^0-9a-zA-Z_]", "_", project_name).lower()
    if pkg[:1].isdigit():
        pkg = f"app_{pkg}"
    return pkg


def list_templates() -> list[Template]:
    """Return built-in templates sorted by name."""
    return [BUILTIN_TEMPLATES[k] for k in sorted(BUILTIN_TEMPLATES)]


def load_custom_template(directory: str | Path) -> Template:
    """Load a custom template from a local directory.

    Format::

        my-template/
          template.json     {"name": "...", "description": "..."}
          files/            everything under here is copied, with
                            __PROJECT_NAME__ etc. tokens replaced

    Only local directories are supported — root_bricks never downloads
    or executes remote templates/hooks.
    """
    root = Path(directory).expanduser()
    manifest_path = root / "template.json"
    files_dir = root / "files"
    if not manifest_path.is_file() or not files_dir.is_dir():
        raise ScaffoldError(
            f"Custom template {root} must contain template.json and a files/ directory."
        )
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ScaffoldError(f"Invalid template.json in {root}: {exc}") from exc
    files: dict[str, str] = {}
    for path in sorted(files_dir.rglob("*")):
        if path.is_file():
            rel = path.relative_to(files_dir).as_posix()
            try:
                files[rel] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                raise ScaffoldError(
                    f"Custom template file {rel} is not UTF-8 text; "
                    "binary files are not supported yet."
                ) from None
    if not files:
        raise ScaffoldError(f"Custom template {root} has no files under files/.")
    return Template(
        name=str(manifest.get("name") or root.name),
        description=str(manifest.get("description") or "Custom template"),
        files=files,
        notes=tuple(manifest.get("notes") or ()),
    )


def load_config(path: str | Path | None = None) -> dict[str, object]:
    """Load user defaults from a config file.

    Looks for ``root-bricks.json`` / ``.root-bricks.json`` (and ``.toml``
    variants when :mod:`tomllib` is available, Python 3.11+) in the current
    directory, then the home directory. Recognised keys: ``author``,
    ``license``, ``template``, ``git``.
    """
    candidates: list[Path] = []
    if path:
        candidates.append(Path(path).expanduser())
    else:
        for base in (Path.cwd(), Path.home()):
            for name in ("root-bricks.json", ".root-bricks.json",
                         "root-bricks.toml", ".root-bricks.toml"):
                candidates.append(base / name)
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            if candidate.suffix == ".toml":
                import sys

                if sys.version_info >= (3, 11):
                    import tomllib
                else:
                    import tomli as tomllib

                with candidate.open("rb") as fh:
                    data = tomllib.load(fh)
            else:
                data = json.loads(candidate.read_text(encoding="utf-8"))
        except Exception as exc:  # config errors must be helpful, not fatal-looking
            raise ScaffoldError(f"Could not read config {candidate}: {exc}") from exc
        if not isinstance(data, dict):
            raise ScaffoldError(f"Config {candidate} must contain a table/object.")
        return data
    if path:
        raise ScaffoldError(f"Config file not found: {path}")
    return {}


def _render(text: str, tokens: dict[str, str]) -> str:
    for key, value in tokens.items():
        text = text.replace(key, value)
    return text


def create_project(
    template_name: str,
    project_name: str,
    *,
    parent: str | Path = ".",
    author: str = "",
    license_name: str = "MIT",
    description: str = "",
    dry_run: bool = False,
    force: bool = False,
    git: bool = False,
    custom_template_dir: str | Path | None = None,
) -> CreateResult:
    """Scaffold ``project_name`` from a template under ``parent``.

    Refuses to write into a non-empty directory unless ``force`` is set
    (and even then only template files are overwritten). ``dry_run``
    reports what would be written without touching the disk.
    """
    validate_project_name(project_name)
    if custom_template_dir:
        template = load_custom_template(custom_template_dir)
    elif template_name in BUILTIN_TEMPLATES:
        template = BUILTIN_TEMPLATES[template_name]
    else:
        known = ", ".join(sorted(BUILTIN_TEMPLATES))
        raise ScaffoldError(
            f"Unknown template {template_name!r}. Built-in templates: {known}. "
            "Or pass --template-dir for a custom template."
        )
    if license_name != "none" and license_name not in LICENSES:
        raise ScaffoldError(
            f"Unknown license {license_name!r}. Choose: {', '.join(LICENSES)}, none."
        )

    root = Path(parent).expanduser() / project_name
    if root.exists() and any(root.iterdir()) and not force:
        raise ScaffoldError(
            f"{root} already exists and is not empty. "
            "Choose another name/location, or pass --force to overwrite template files."
        )

    tokens = {
        "__PROJECT_NAME__": project_name,
        "__PACKAGE_NAME__": package_name(project_name),
        "__AUTHOR__": author or "Your Name",
        "__LICENSE__": license_name,
        "__YEAR__": str(date.today().year),
        "__DESCRIPTION__": description or f"{project_name} — built with root_bricks.",
        "__TEMPLATE__": template.name,
    }

    planned: dict[Path, str] = {}
    for rel, content in template.files.items():
        planned[root / Path(_render(rel, tokens))] = _render(content, tokens)
    if license_name != "none":
        planned[root / "LICENSE"] = _render(LICENSES[license_name], tokens)
    # Answers file (Copier-style): how this project was generated, no secrets.
    answers = {
        "template": template.name,
        "project_name": project_name,
        "author": tokens["__AUTHOR__"],
        "license": license_name,
        "generated_by": "root_bricks",
    }
    planned[root / ".root-bricks.json"] = json.dumps(answers, indent=2) + "\n"

    result = CreateResult(root=root, template=template.name, dry_run=dry_run)
    result.files = sorted(planned)
    result.notes = [_render(n, tokens) for n in template.notes]

    if dry_run:
        return result

    for path, content in planned.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    if git:
        git_exe = shutil.which("git")
        if not git_exe:
            result.notes.append("git not found on PATH — skipped git init.")
        else:
            proc = _subprocess_run(
                [git_exe, "init", "-q"], cwd=root,
                capture_output=True, text=True, timeout=60, check=False,
            )
            if proc.returncode != 0:
                result.notes.append(f"git init failed: {proc.stderr.strip()}")
            else:
                result.notes.append("Initialised a git repository.")
    return result


def doctor() -> list[tuple[str, bool, str]]:
    """Check the local toolchain; returns (check, ok, detail) rows."""
    import platform
    import sys

    rows: list[tuple[str, bool, str]] = []
    version = sys.version_info
    rows.append((
        "Python >= 3.10",
        version >= (3, 10),
        f"{platform.python_version()} on {platform.system()}",
    ))
    for tool, needed_for in (
        ("git", "--git init and version control"),
        ("node", "express / react-vite / mern templates"),
        ("npm", "express / react-vite / mern templates"),
    ):
        found = shutil.which(tool)
        rows.append((tool, bool(found), found or f"not found (needed for {needed_for})"))
    rows.append(("Built-in templates", True, f"{len(BUILTIN_TEMPLATES)} available"))
    cwd = Path.cwd()
    rows.append(("Current directory writable", _writable(cwd), str(cwd)))
    return rows


def _writable(path: Path) -> bool:
    import os

    return os.access(path, os.W_OK)


def validate_project(path: str | Path) -> list[str]:
    """Validate a generated project; returns a list of problems (empty = OK)."""
    root = Path(path).expanduser()
    problems: list[str] = []
    if not root.is_dir():
        return [f"{root} is not a directory"]
    if not (root / "README.md").is_file():
        problems.append("README.md is missing")
    if not (root / ".gitignore").is_file():
        problems.append(".gitignore is missing")
    for file in sorted(root.rglob("*")):
        if not file.is_file() or ".git" in file.parts:
            continue
        rel = file.relative_to(root).as_posix()
        if file.suffix == ".json":
            try:
                json.loads(file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                problems.append(f"{rel}: invalid JSON ({exc})")
        if file.suffix == ".py":
            try:
                compile(file.read_text(encoding="utf-8"), rel, "exec")
            except (SyntaxError, UnicodeDecodeError) as exc:
                problems.append(f"{rel}: Python syntax error ({exc})")
        if file.suffix in {".md", ".py", ".js", ".jsx", ".json", ".toml", ".html"}:
            try:
                text = file.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            allowed = {"__name__", "__main__", "__init__", "__version__", "__all__"}
            leftovers = sorted(set(re.findall(r"__[A-Z_]+__", text)) - allowed)
            if leftovers:
                problems.append(f"{rel}: unreplaced template token(s) {', '.join(leftovers)}")
    return problems
