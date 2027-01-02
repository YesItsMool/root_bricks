"""Tests for the v3 CLI (cli.app): compat, v3 commands, JSON, exit codes."""

import itertools
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from root_bricks import __version__
from root_bricks.cli import app as cli_app
from root_bricks.cli import main
from root_bricks.cli.app import main as app_main
from root_bricks.cli.output import emit, emit_error

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolated_env(tmp_path, monkeypatch):
    monkeypatch.setenv("ROOT_BRICKS_CONFIG", str(tmp_path / "config" / "config.toml"))
    monkeypatch.delenv("ROOT_BRICKS_BRICK_PATHS", raising=False)
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)


def create_v3(tmp_path, name="my-api", *extra):
    return main([
        "create", name, "--preset", "fastapi-api", "-o", str(tmp_path),
        "--yes", "--no-hooks", *extra,
    ])


# -- basics: help / version / output helpers -------------------------------


def test_no_args_shows_help(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "root-bricks create" in out
    assert "root-bricks plan" in out


def test_help_command(capsys):
    assert main(["help"]) == 0
    assert "root-bricks create" in capsys.readouterr().out


def test_version_flag_system_exit(capsys):
    with pytest.raises(SystemExit) as exc:
        app_main(["--version"])
    assert exc.value.code == 0
    assert f"root-bricks {__version__}" in capsys.readouterr().out


def test_version_command_and_json(capsys):
    assert main(["version"]) == 0
    assert f"root-bricks {__version__}" in capsys.readouterr().out
    assert main(["version", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "name": "root-bricks", "version": __version__,
    }
    assert main(["--json", "--version"]) == 0
    assert json.loads(capsys.readouterr().out)["version"] == __version__


def test_output_helpers(capsys):
    emit({"a": 1}, "human", True)
    assert json.loads(capsys.readouterr().out) == {"a": 1}
    emit({"a": 1}, "human", False)
    assert capsys.readouterr().out == "human\n"
    assert emit_error("boom", 3, True) == 3
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"error": "boom", "exit_code": 3}
    assert captured.err == ""
    assert emit_error("boom", 2, False) == 2
    assert "error: boom" in capsys.readouterr().err


def test_unknown_command_and_flag_exit_2(capsys):
    assert main(["frobnicate"]) == 2
    assert main(["list", "--bogus"]) == 2
    assert main(["list", "--bogus", "--json"]) == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["exit_code"] == 2


# -- list / info ------------------------------------------------------------


def test_list_sections(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "Bricks:" in out and "Presets:" in out and "Legacy templates:" in out
    assert "mern" in out and "python-package" in out and "fastapi" in out


def test_list_json(capsys):
    assert main(["list", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    brick_names = {brick["name"] for brick in data["bricks"]}
    assert {"base", "fastapi", "express", "docker"} <= brick_names
    preset_names = {preset["name"] for preset in data["presets"]}
    assert {"mern", "fastapi-api", "express-api"} <= preset_names
    legacy_names = {t["name"] for t in data["legacy_templates"]}
    assert "python-package" in legacy_names


def test_list_category_and_search(capsys):
    assert main(["list", "--category", "backend", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["bricks"]
    assert all(brick["category"] == "backend" for brick in data["bricks"])
    assert data["presets"] == [] and data["legacy_templates"] == []
    assert main(["list", "--search", "postgres", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [brick["name"] for brick in data["bricks"]] == ["postgres"]


def test_info_brick_preset_legacy(capsys):
    assert main(["info", "fastapi"]) == 0
    out = capsys.readouterr().out
    assert "Brick: fastapi" in out and "backend_port" in out
    assert main(["info", "mern", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["kind"] == "preset" and "express" in data["bricks"]
    assert main(["info", "python-package"]) == 0
    assert "Legacy template: python-package" in capsys.readouterr().out


def test_info_unknown_and_missing(capsys):
    assert main(["info", "nope"]) == 1
    assert "unknown" in capsys.readouterr().err
    assert main(["info"]) == 2
    assert "required" in capsys.readouterr().err


# -- legacy compat ----------------------------------------------------------


def test_legacy_create_and_validate(tmp_path, capsys):
    assert main(["create", "fastapi", "my-api", "-o", str(tmp_path),
                 "--author", "Tester"]) == 0
    assert (tmp_path / "my-api" / "app" / "main.py").is_file()
    assert main(["validate", str(tmp_path / "my-api")]) == 0
    assert "OK" in capsys.readouterr().out


def test_legacy_dry_run_and_init_alias(tmp_path, capsys):
    assert main(["create", "mern", "shop", "-o", str(tmp_path), "--dry-run"]) == 0
    assert not (tmp_path / "shop").exists()
    assert "Dry run" in capsys.readouterr().out
    assert main(["init", "static-site", "site", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "site" / "index.html").is_file()


def test_legacy_unknown_template_exit_1(tmp_path, capsys):
    assert main(["create", "nope", "x", "-o", str(tmp_path)]) == 1
    assert "Unknown template" in capsys.readouterr().err


def test_create_no_args_noninteractive_exit_2(capsys):
    assert main(["create"]) == 2
    assert "required" in capsys.readouterr().err


def test_create_two_positionals_rejects_v3_flags(tmp_path, capsys):
    assert main(["create", "mern", "shop", "--preset", "mern",
                 "-o", str(tmp_path)]) == 2
    assert "legacy template form" in capsys.readouterr().err


# -- v3 create / plan / diff -------------------------------------------------


def test_v3_create_preset(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    project = tmp_path / "my-api"
    assert (project / ".root-bricks" / "manifest.json").is_file()
    assert (project / ".root-bricks" / "lock.json").is_file()
    assert (project / "README.md").is_file()
    assert "Created" in capsys.readouterr().out
    assert main(["validate", str(project)]) == 0
    assert "OK" in capsys.readouterr().out


def test_v3_create_json(tmp_path, capsys):
    assert main(["create", "json-app", "--brick", "fastapi", "--brick", "postgres",
                 "-o", str(tmp_path), "--yes", "--no-hooks", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["created"] is True
    assert data["target"] == str(tmp_path / "json-app")
    assert data["written"]
    assert (tmp_path / "json-app" / ".root-bricks" / "manifest.json").is_file()


def test_v3_create_dry_run_writes_nothing(tmp_path, capsys):
    assert main(["create", "dry", "--preset", "mern", "-o", str(tmp_path),
                 "--yes", "--dry-run"]) == 0
    assert not (tmp_path / "dry").exists()
    assert "Dry run" in capsys.readouterr().out
    assert main(["create", "dry", "--preset", "mern", "-o", str(tmp_path),
                 "--yes", "--dry-run", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["dry_run"] is True and data["created"] is False
    assert data["files"]


def test_create_name_only_yes_is_usage_error(capsys):
    assert main(["create", "solo", "--yes"]) == 2
    err = capsys.readouterr().err
    assert "required" in err and "--preset" in err
    assert main(["create", "solo", "--yes", "--json"]) == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["exit_code"] == 2 and "required" in payload["error"]


def test_create_unknown_brick_and_conflict_and_validation(tmp_path, capsys):
    assert main(["create", "x", "--brick", "nope", "-o", str(tmp_path),
                 "--yes"]) == 1
    capsys.readouterr()
    assert main(["create", "clash", "--brick", "fastapi", "--brick", "express",
                 "-o", str(tmp_path), "--yes", "--no-hooks"]) == 4
    capsys.readouterr()
    assert main(["create", "bad", "--preset", "fastapi-api",
                 "--set", "backend_port=99999", "-o", str(tmp_path),
                 "--yes"]) == 3
    assert "backend_port" in capsys.readouterr().err


def test_create_invalid_set_flag(capsys):
    assert main(["create", "x", "--preset", "mern", "--set", "noequals",
                 "--yes"]) == 2
    assert "key=value" in capsys.readouterr().err


def test_plan_and_diff(tmp_path, capsys):
    assert main(["plan", "planned", "--preset", "express-api",
                 "-o", str(tmp_path), "--yes"]) == 0
    out = capsys.readouterr().out
    assert "Plan for" in out and "create" in out
    assert not (tmp_path / "planned").exists()
    assert main(["plan", "planned", "--preset", "express-api",
                 "-o", str(tmp_path), "--yes", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["command"] == "plan" and data["counts"]["create"] > 0
    assert main(["diff", "planned", "--preset", "express-api",
                 "-o", str(tmp_path), "--yes"]) == 0
    assert "+++" in capsys.readouterr().out


def test_diff_after_create_is_empty(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    capsys.readouterr()
    assert main(["diff", "my-api", "--preset", "fastapi-api",
                 "-o", str(tmp_path), "--yes"]) == 0
    assert "No differences" in capsys.readouterr().out


def test_plan_missing_name_and_selection(capsys):
    assert main(["plan"]) == 2
    assert "required" in capsys.readouterr().err
    assert main(["plan", "x", "--yes"]) == 2
    assert "required" in capsys.readouterr().err


def test_answers_file_and_set_override(tmp_path, capsys):
    answers = tmp_path / "answers.yaml"
    answers.write_text(
        "preset: fastapi-api\nvariables:\n  author: Answers Author\n"
        "  backend_port: 9100\n",
        encoding="utf-8",
    )
    assert main(["plan", "ans", "--answers", str(answers), "-o", str(tmp_path),
                 "--yes", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["variables"]["author"] == "Answers Author"
    assert data["variables"]["backend_port"] == 9100
    assert main(["plan", "ans", "--answers", str(answers),
                 "--set", "backend_port=9200", "-o", str(tmp_path),
                 "--yes", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["variables"]["backend_port"] == 9200


def test_config_defaults_feed_create(tmp_path, capsys):
    assert main(["config", "set", "author", "Config Author"]) == 0
    assert main(["config", "set", "default_preset", "express-api"]) == 0
    capsys.readouterr()
    # No --preset: default_preset from config selects the bricks.
    assert main(["create", "from-config", "-o", str(tmp_path),
                 "--yes", "--no-hooks"]) == 0
    manifest = json.loads(
        (tmp_path / "from-config" / ".root-bricks" / "manifest.json")
        .read_text(encoding="utf-8")
    )
    assert "Config Author" in json.dumps(manifest)


def test_create_refuses_overwrite_then_force(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    readme = tmp_path / "my-api" / "README.md"
    readme.write_text("hand edited\n", encoding="utf-8")
    capsys.readouterr()
    assert create_v3(tmp_path) == 1
    capsys.readouterr()
    assert create_v3(tmp_path, "my-api", "--force") == 0
    assert readme.read_text(encoding="utf-8") != "hand edited\n"


# -- validate / doctor / config commands ------------------------------------


def test_validate_all_builtin_bricks(capsys):
    assert main(["validate"]) == 0
    out = capsys.readouterr().out
    assert "OK" in out and "fastapi" in out
    assert main(["validate", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["ok"] is True and data["bricks"]


def test_validate_brick_dir_and_missing_path(capsys):
    brick_dir = REPO_ROOT / "src" / "root_bricks" / "bricks" / "fastapi"
    assert main(["validate", str(brick_dir)]) == 0
    assert "OK" in capsys.readouterr().out
    assert main(["validate", "/nonexistent/path/xyz"]) == 1
    capsys.readouterr()


def test_validate_tampered_project_exit_3(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    (tmp_path / "my-api" / "README.md").write_text("tampered\n", encoding="utf-8")
    capsys.readouterr()
    assert main(["validate", str(tmp_path / "my-api")]) == 3
    assert "problem" in capsys.readouterr().out


def test_doctor_command(capsys):
    assert main(["doctor"]) == 0
    assert "toolchain check" in capsys.readouterr().out
    assert main(["doctor", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["ok"] is True
    assert any(check["name"] == "jinja2" for check in data["checks"])


def test_doctor_project(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    capsys.readouterr()
    assert main(["doctor", "--project", str(tmp_path / "my-api")]) == 0
    assert "Lockfile hashes" in capsys.readouterr().out
    assert main(["doctor", "--project", str(tmp_path / "missing")]) == 1
    capsys.readouterr()


def test_config_command_roundtrip(capsys):
    assert main(["config", "list"]) == 0
    assert "no config set" in capsys.readouterr().out
    assert main(["config", "set", "author", "Mulchand", "Chandravanshi"]) == 0
    assert "Mulchand Chandravanshi" in capsys.readouterr().out
    assert main(["config", "get", "author"]) == 0
    assert capsys.readouterr().out.strip() == "Mulchand Chandravanshi"
    assert main(["config", "list", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["config"]["author"] == "Mulchand Chandravanshi"
    assert main(["config"]) == 0
    assert "author" in capsys.readouterr().out


def test_config_command_errors(capsys):
    assert main(["config", "get", "license"]) == 1
    assert "not set" in capsys.readouterr().err
    assert main(["config", "set", "bogus", "x"]) == 2
    assert "Unknown config key" in capsys.readouterr().err
    assert main(["config", "get", "bogus"]) == 2
    capsys.readouterr()
    assert main(["config", "frobnicate"]) == 2
    capsys.readouterr()
    assert main(["config", "set", "author"]) == 2
    capsys.readouterr()


# -- interactive -------------------------------------------------------------


def feed_input(monkeypatch, answers):
    iterator = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(iterator))


def test_interactive_create_prompts_variables(tmp_path, monkeypatch, capsys):
    feed_input(monkeypatch, itertools.repeat(""))
    assert main(["create", "inter", "--preset", "fastapi-api",
                 "-o", str(tmp_path), "--interactive", "--no-hooks"]) == 0
    assert (tmp_path / "inter" / ".root-bricks" / "manifest.json").is_file()


def test_interactive_selection_prompt(tmp_path, monkeypatch, capsys):
    answers = itertools.chain(["express-api"], itertools.repeat(""))
    feed_input(monkeypatch, answers)
    assert main(["create", "chosen", "-o", str(tmp_path),
                 "--interactive", "--no-hooks"]) == 0
    assert (tmp_path / "chosen" / ".root-bricks" / "manifest.json").is_file()


def test_interactive_wizard_no_args(tmp_path, monkeypatch, capsys):
    answers = itertools.chain(["wiz", "express-api"], itertools.repeat(""))
    feed_input(monkeypatch, answers)
    assert main(["create", "-o", str(tmp_path),
                 "--interactive", "--no-hooks"]) == 0
    assert (tmp_path / "wiz" / ".root-bricks" / "manifest.json").is_file()


def test_interactive_eof_exit_2(tmp_path, monkeypatch, capsys):
    def raising_input(prompt=""):
        raise EOFError

    monkeypatch.setattr("builtins.input", raising_input)
    assert main(["create", "x", "--preset", "fastapi-api",
                 "-o", str(tmp_path), "--interactive"]) == 2
    assert "stdin is closed" in capsys.readouterr().err


def test_legacy_wizard_when_no_v3(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli_app, "_get_api", lambda: None)
    feed_input(monkeypatch, ["static-site", "site", "", "", "n"])
    assert main(["create", "-o", str(tmp_path), "--interactive"]) == 0
    assert (tmp_path / "site" / "index.html").is_file()


# -- dispatch with a fake engine (parsing/seam coverage) ---------------------


def fake_engine(monkeypatch, tmp_path):
    captured = {}
    brick = SimpleNamespace(
        name="fastapi", version="1.0.0", category="backend",
        description="API brick", source="builtin", requires=("base",),
        conflicts=(), provides=("backend",), exclusive=("backend",),
        tags=("api",), variables=(), path=tmp_path / "fastapi",
        to_dict=lambda: {"name": "fastapi", "kind": "brick"},
    )
    preset = SimpleNamespace(
        name="fastapi-api", description="API preset",
        bricks=("base", "fastapi"), variables={},
        to_dict=lambda: {"name": "fastapi-api", "kind": "preset",
                         "bricks": ["base", "fastapi"]},
    )

    def plan_project(spec, registry=None):
        captured["plan_spec"] = spec
        return SimpleNamespace(
            summary=lambda: {"project_name": spec.name, "counts": {"create": 1},
                             "files": [{"path": "README.md", "action": "create"}]},
            diff=lambda target: "--- a/README.md\n+++ b/README.md\n",
            actions=[SimpleNamespace(path="README.md", action="create",
                                     source_brick="base", content=b"# hi\n")],
            bricks=("base", "fastapi"), notes=(), target=spec.target_dir,
        )

    def create_project(spec, *, force=False, run_hooks=False, registry=None):
        captured["spec"] = spec
        captured["force"] = force
        captured["run_hooks"] = run_hooks
        return SimpleNamespace(
            target=spec.target_dir, written=("README.md",), skipped=(),
            manifest_path=spec.target_dir / ".root-bricks" / "manifest.json",
            hooks_run=(), skipped_hooks=0,
        )

    api = SimpleNamespace(
        list_bricks=lambda registry=None: (brick,),
        list_presets=lambda registry=None: (preset,),
        plan_project=plan_project,
        create_project=create_project,
        validate_brick=lambda path: brick,
    )
    monkeypatch.setattr(cli_app, "_get_api", lambda: api)
    monkeypatch.setattr(cli_app, "_load_registry",
                        lambda config, strict=False: (None, None))
    return captured


def test_fake_engine_create_dispatch(monkeypatch, tmp_path, capsys):
    captured = fake_engine(monkeypatch, tmp_path)
    assert main(["config", "set", "author", "Config Author"]) == 0
    capsys.readouterr()
    assert main(["create", "fake-app", "--preset", "fastapi-api",
                 "--brick", "docker", "--set", "backend_port=9000",
                 "--set", "debug=true", "-o", str(tmp_path),
                 "--yes", "--no-hooks", "--force", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["created"] is True
    spec = captured["spec"]
    assert spec.name == "fake-app"
    assert spec.preset == "fastapi-api"
    assert tuple(spec.bricks) == ("docker",)
    assert spec.variables["backend_port"] == 9000
    assert spec.variables["debug"] is True
    assert spec.defaults["author"] == "Config Author"
    assert spec.target_dir == tmp_path / "fake-app"
    assert captured["force"] is True
    assert captured["run_hooks"] is False


def test_fake_engine_plan_diff_info(monkeypatch, tmp_path, capsys):
    fake_engine(monkeypatch, tmp_path)
    assert main(["plan", "fake-app", "--preset", "fastapi-api",
                 "-o", str(tmp_path), "--yes", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["counts"] == {"create": 1}
    assert main(["diff", "fake-app", "--preset", "fastapi-api",
                 "-o", str(tmp_path), "--yes"]) == 0
    assert "+++ b/README.md" in capsys.readouterr().out
    assert main(["info", "fastapi", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["name"] == "fastapi"


def test_engine_unavailable_create_is_honest(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli_app, "_get_api", lambda: None)
    assert main(["create", "x", "--preset", "mern", "-o", str(tmp_path),
                 "--yes"]) == 1
    assert "not available" in capsys.readouterr().err
    # Legacy list still works without the v3 engine.
    monkeypatch.setattr(cli_app, "_load_registry",
                        lambda config, strict=False: (None, "registry unavailable"))
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "python-package" in out and "unavailable" in out


def test_config_brick_paths_extend_registry(tmp_path, capsys):
    brick_dir = tmp_path / "my-bricks" / "hello"
    (brick_dir / "files").mkdir(parents=True)
    (brick_dir / "brick.toml").write_text(
        '[brick]\nname = "hello"\nversion = "0.1.0"\ncategory = "base"\n'
        'description = "Says hello"\n',
        encoding="utf-8",
    )
    (brick_dir / "files" / "hello.txt").write_text("hello\n", encoding="utf-8")
    assert main(["config", "set", "brick_paths", str(tmp_path / "my-bricks")]) == 0
    capsys.readouterr()
    assert main(["--json", "list"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "hello" in {brick["name"] for brick in data["bricks"]}
    assert main(["create", "hi", "--brick", "hello", "-o", str(tmp_path),
                 "--yes", "--no-hooks"]) == 0
    assert (tmp_path / "hi" / "hello.txt").read_text(encoding="utf-8") == "hello\n"


def test_validate_invalid_brick_dir_exit_3(tmp_path, capsys):
    brick_dir = tmp_path / "broken"
    brick_dir.mkdir()
    (brick_dir / "brick.toml").write_text("[brick]\nname = 42\n", encoding="utf-8")
    assert main(["validate", str(brick_dir)]) == 3
    assert capsys.readouterr().err


def test_json_flag_before_command_error(tmp_path, capsys):
    assert main(["--json", "create", "solo", "--yes"]) == 2
    payload = json.loads(capsys.readouterr().out)
    assert payload["exit_code"] == 2


# -- Wave 3B: opt-in hooks, opt-in plugins, validate --allow-modified, schema --out


def _make_hooked_brick(tmp_path: Path) -> Path:
    import os
    import shlex
    import subprocess
    import sys

    args = [sys.executable, "-c", "open('hook.txt','w',encoding='utf-8').write('ran')"]
    cmd = (
        subprocess.list2cmdline(args)
        if os.name == "nt"
        else " ".join(shlex.quote(a) for a in args)
    )
    brick_dir = tmp_path / "my-bricks" / "hooked"
    (brick_dir / "files").mkdir(parents=True)
    (brick_dir / "brick.toml").write_text(
        '[brick]\nname = "hooked"\nversion = "0.1.0"\ncategory = "base"\n'
        'description = "Hooked brick"\n\n'
        f"[hooks]\npost_apply = [{json.dumps(cmd)}]\n",
        encoding="utf-8",
    )
    (brick_dir / "files" / "a.txt").write_text("a\n", encoding="utf-8")
    return tmp_path / "my-bricks"


def test_create_hooks_opt_in_and_conflict(tmp_path, capsys):
    bricks_root = _make_hooked_brick(tmp_path)
    assert main(["config", "set", "brick_paths", str(bricks_root)]) == 0
    capsys.readouterr()

    # Conflict exits 2 even before generation.
    assert main(["create", "conflict", "--brick", "hooked", "-o", str(tmp_path),
                 "--yes", "--allow-hooks", "--no-hooks"]) == 2
    assert "cannot combine" in capsys.readouterr().err

    # Default skips hook and notes --allow-hooks in human and JSON output.
    assert main(["create", "default-app", "--brick", "hooked", "-o", str(tmp_path),
                 "--yes"]) == 0
    out = capsys.readouterr().out
    assert "skipped 1 post_apply hook(s)" in out
    assert "--allow-hooks" in out
    assert not (tmp_path / "default-app" / "hook.txt").exists()

    assert main(["create", "default-json", "--brick", "hooked", "-o", str(tmp_path),
                 "--yes", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["hooks_run"] == []
    assert payload["skipped_hooks"] == 1
    assert not (tmp_path / "default-json" / "hook.txt").exists()

    # Explicit --allow-hooks executes the hook.
    assert main(["create", "opted-in", "--brick", "hooked", "-o", str(tmp_path),
                 "--yes", "--allow-hooks", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["hooks_run"]) == 1
    assert payload["skipped_hooks"] == 0
    assert (tmp_path / "opted-in" / "hook.txt").read_text(encoding="utf-8") == "ran"


def test_plugins_disabled_by_default_and_allow_plugins_enables(monkeypatch, capsys):
    calls: list[str] = []

    class FakeEP:
        name = "ep-brick"

        def load(self):
            calls.append("loaded")
            raise RuntimeError("fake plugin invoked")

    def fake_entry_points(group: str):
        calls.append(f"list:{group}")
        return [FakeEP()]

    monkeypatch.setattr(
        "root_bricks.registry.registry.metadata.entry_points", fake_entry_points
    )

    for argv in (
        ["list", "--json"],
        ["info", "fastapi", "--json"],
        ["validate", "--json"],
        ["explain", "--all", "--format", "json"],
        ["schema", "catalog"],
        ["doctor", "--json"],
    ):
        assert main(argv) == 0
        capsys.readouterr()
    assert calls == []

    # Opt-in works both after and before the subcommand.
    assert main(["list", "--allow-plugins", "--json"]) == 0
    capsys.readouterr()
    assert "loaded" in calls

    calls.clear()
    assert main(["--allow-plugins", "doctor", "--json"]) == 0
    capsys.readouterr()
    assert "loaded" in calls


def test_validate_allow_modified_and_hard_failures(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    project = tmp_path / "my-api"
    capsys.readouterr()

    # Modified file fails without --allow-modified, warns with exit 0 when passed.
    readme = project / "README.md"
    readme.write_text("user edited\n", encoding="utf-8")
    assert main(["validate", str(project)]) == 3
    capsys.readouterr()

    assert main(["validate", str(project), "--allow-modified"]) == 0
    out = capsys.readouterr().out
    assert "warning" in out.lower()
    assert "hashes match" not in out.lower()

    assert main(["validate", str(project), "--allow-modified", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert payload["allow_modified"] is True
    assert payload["problems"] == []
    assert len(payload["warnings"]) == 1

    # Deleted managed file ALWAYS fails even with --allow-modified.
    readme.unlink()
    assert main(["validate", str(project), "--allow-modified", "--json"]) == 3
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert payload["allow_modified"] is True
    assert any("missing" in p for p in payload["problems"])

    # .root-bricks/ without manifest.json dispatches to v3 validator (exit 3).
    partial = tmp_path / "partial"
    (partial / ".root-bricks").mkdir(parents=True)
    assert main(["validate", str(partial), "--json"]) == 3
    payload = json.loads(capsys.readouterr().out)
    assert payload["kind"] == "project"
    assert payload["ok"] is False

    # Non-dict manifest.json fails with exit 3.
    (partial / ".root-bricks" / "manifest.json").write_text("[]", encoding="utf-8")
    assert main(["validate", str(partial), "--json"]) == 3
    payload = json.loads(capsys.readouterr().out)
    assert payload["kind"] == "project"
    assert any("expected JSON object" in p for p in payload["problems"])


def test_validate_missing_lockfile_warns_not_hashes_match(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    project = tmp_path / "my-api"
    (project / ".root-bricks" / "lock.json").unlink()
    capsys.readouterr()

    assert main(["validate", str(project)]) == 0
    out = capsys.readouterr().out
    assert "warning" in out.lower()
    assert "hashes match" not in out.lower()


def test_validate_symlink_escape_exit_3_even_with_allow_modified(tmp_path, capsys):
    assert create_v3(tmp_path) == 0
    project = tmp_path / "my-api"
    outside = tmp_path / "outside.txt"
    outside.write_text("secret\n", encoding="utf-8")
    link = project / "escape.txt"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("symlinks unavailable on this platform")
    lock_path = project / ".root-bricks" / "lock.json"
    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    lock_data["files"].append(
        {"path": "escape.txt", "sha256": "0" * 64, "brick": "base"}
    )
    lock_path.write_text(json.dumps(lock_data), encoding="utf-8")
    capsys.readouterr()

    assert main(["validate", str(project), "--allow-modified", "--json"]) == 3
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert any("escapes project root" in p for p in payload["problems"])


def test_schema_out_atomic_write_and_error(tmp_path, monkeypatch, capsys):
    import os

    dest = tmp_path / "out" / "manifest.json"
    fsync_calls: list[int] = []
    real_fsync = os.fsync

    def spy_fsync(fd: int) -> None:
        fsync_calls.append(fd)
        real_fsync(fd)

    monkeypatch.setattr(os, "fsync", spy_fsync)
    assert main(["schema", "manifest", "--out", str(dest), "--json"]) == 0
    assert fsync_calls
    raw = dest.read_bytes()
    assert b"\r\n" not in raw
    assert list(dest.parent.glob("*.tmp")) == []

    # Writing over an existing directory fails cleanly with exit 1 and cleans up temp file.
    dir_dest = tmp_path / "as-dir"
    dir_dest.mkdir()
    capsys.readouterr()
    assert main(["schema", "manifest", "--out", str(dir_dest), "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["exit_code"] == 1
    assert list(tmp_path.glob("*.tmp")) == []
