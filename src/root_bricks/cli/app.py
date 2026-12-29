"""root_bricks v2 command-line interface.

Subcommands: ``list``, ``create`` (alias ``init``/``new``), ``doctor``,
``validate``. The legacy full-stack generator remains available via
``root-bricks run ...`` and ``root-bricks interactive``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from root_bricks import __version__
from root_bricks.scaffold import (
    ScaffoldError,
    create_project,
    doctor,
    list_templates,
    load_config,
    validate_project,
)

HELP = """root-bricks — scaffold complete projects, frontend + backend linked.

Usage:
  root-bricks list                      Show built-in templates
  root-bricks create <template> <name>  Create a project (non-interactive)
  root-bricks create                    Interactive create wizard
  root-bricks doctor                    Check Python/git/node toolchain
  root-bricks validate [path]           Validate a generated project
  root-bricks run --project_name ...    Legacy full-stack generator
  root-bricks interactive               Legacy interactive wizard
  root-bricks --version

Examples:
  root-bricks create mern my-shop --git
  root-bricks create fastapi my-api --author "Mulchand" --license MIT
  root-bricks create python-package my-lib --dry-run
"""


def _cmd_list(_args: argparse.Namespace) -> int:
    print("Built-in templates:\n")
    for template in list_templates():
        print(f"  {template.name:<16} {template.description}")
    print("\nCreate one with: root-bricks create <template> <project-name>")
    return 0


def _prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    answer = input(f"{label}{suffix}: ").strip()
    return answer or default


def _cmd_create(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    template = args.template or str(config.get("template") or "")
    name = args.name or ""
    author = args.author or str(config.get("author") or "")
    license_name = args.license or str(config.get("license") or "MIT")
    git = args.git or bool(config.get("git"))

    if not template or not name:
        if not sys.stdin.isatty():
            print(
                "error: template and project name are required in "
                "non-interactive mode, e.g. root-bricks create mern my-app",
                file=sys.stderr,
            )
            return 2
        print("root_bricks create wizard (Ctrl+C to cancel)\n")
        for template_info in list_templates():
            print(f"  {template_info.name:<16} {template_info.description}")
        template = template or _prompt("\nTemplate", "mern")
        name = name or _prompt("Project name")
        author = author or _prompt("Author", "")
        license_name = _prompt("License (MIT/Apache-2.0/GPL-3.0/none)", license_name)
        git = git or _prompt("Initialise git? (y/N)", "n").lower().startswith("y")

    result = create_project(
        template,
        name,
        parent=args.output,
        author=author,
        license_name=license_name,
        description=args.description or "",
        dry_run=args.dry_run,
        force=args.force,
        git=git,
        custom_template_dir=args.template_dir,
    )
    if result.dry_run:
        print(f"Dry run — would create {result.root} from template '{result.template}':")
        for path in result.files:
            print(f"  {path.relative_to(result.root.parent).as_posix()}")
        print("Nothing was written.")
        return 0
    print(f"Created {result.root} from template '{result.template}' "
          f"({len(result.files)} files).")
    for note in result.notes:
        print(f"  note: {note}")
    if result.notes:
        print("\nNext steps:")
        for step in result.notes:
            if not step.startswith(("git", "Initialised")):
                print(f"  cd {name} && {step}" if not step.startswith("cd ") else f"  {step}")
    return 0


def _cmd_doctor(_args: argparse.Namespace) -> int:
    print(f"root_bricks {__version__} — toolchain check\n")
    all_ok = True
    for check, ok, detail in doctor():
        mark = "ok " if ok else "MISS"
        if check.startswith("Python") and not ok:
            all_ok = False
        print(f"  [{mark}] {check:<28} {detail}")
    print("\nPython is the only hard requirement; node/npm are needed only "
          "for the JavaScript templates.")
    return 0 if all_ok else 1


def _cmd_validate(args: argparse.Namespace) -> int:
    problems = validate_project(Path(args.path))
    if problems:
        print(f"{args.path}: {len(problems)} problem(s)")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"{args.path}: OK — README, .gitignore, JSON and Python syntax all check out.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the v2 argument parser."""
    parser = argparse.ArgumentParser(prog="root-bricks", description=HELP)
    parser.add_argument("--version", "-V", action="version",
                        version=f"root-bricks {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="Show built-in templates")

    create = sub.add_parser("create", aliases=["init", "new"],
                            help="Create a project from a template")
    create.add_argument("template", nargs="?", help="Template name (see: root-bricks list)")
    create.add_argument("name", nargs="?", help="Project name / directory")
    create.add_argument("--output", "-o", default=".",
                        help="Parent directory (default: current directory)")
    create.add_argument("--author", default="", help="Author name for README/LICENSE")
    create.add_argument("--license", default="",
                        choices=["", "MIT", "Apache-2.0", "GPL-3.0", "none"],
                        help="Licence (default: MIT or config value)")
    create.add_argument("--description", default="", help="One-line project description")
    create.add_argument("--dry-run", action="store_true",
                        help="Show what would be created, write nothing")
    create.add_argument("--force", action="store_true",
                        help="Overwrite template files in an existing directory")
    create.add_argument("--git", action="store_true", help="Initialise a git repository")
    create.add_argument("--template-dir", default=None,
                        help="Custom template directory (template.json + files/)")
    create.add_argument("--config", default=None,
                        help="Config file with author/license/template/git defaults")

    sub.add_parser("doctor", help="Check the local toolchain")

    validate = sub.add_parser("validate", help="Validate a generated project")
    validate.add_argument("path", nargs="?", default=".", help="Project directory")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the v2 CLI; returns a process exit code."""
    args = build_parser().parse_args(argv)
    handlers = {
        "list": _cmd_list,
        "create": _cmd_create,
        "init": _cmd_create,
        "new": _cmd_create,
        "doctor": _cmd_doctor,
        "validate": _cmd_validate,
    }
    handler = handlers.get(args.command or "")
    if handler is None:
        print(HELP)
        return 0
    try:
        return handler(args)
    except ScaffoldError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130
