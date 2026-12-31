"""Tests for the v2 CLI dispatch (list/create/doctor/validate/version)."""

import pytest

from root_bricks.cli import main
from root_bricks.cli.app import main as app_main


def test_version(capsys):
    with pytest.raises(SystemExit) as exc:
        app_main(["--version"])
    assert exc.value.code == 0
    assert "root-bricks 0.3.0.dev2" in capsys.readouterr().out


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "mern" in out and "python-package" in out


def test_create_and_validate(tmp_path, capsys):
    assert main(["create", "fastapi", "my-api", "-o", str(tmp_path),
                 "--author", "Tester"]) == 0
    assert (tmp_path / "my-api" / "app" / "main.py").is_file()
    assert main(["validate", str(tmp_path / "my-api")]) == 0
    assert "OK" in capsys.readouterr().out


def test_create_dry_run(tmp_path, capsys):
    assert main(["create", "mern", "shop", "-o", str(tmp_path), "--dry-run"]) == 0
    assert not (tmp_path / "shop").exists()
    assert "Dry run" in capsys.readouterr().out


def test_create_unknown_template_exit_1(tmp_path, capsys):
    assert main(["create", "nope", "x", "-o", str(tmp_path)]) == 1
    assert "Unknown template" in capsys.readouterr().err


def test_create_noninteractive_missing_args(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    assert main(["create"]) == 2
    assert "required" in capsys.readouterr().err


def test_doctor(capsys):
    assert main(["doctor"]) == 0
    assert "toolchain check" in capsys.readouterr().out


def test_no_args_shows_help(capsys):
    assert main([]) == 0
    assert "root-bricks create" in capsys.readouterr().out


def test_init_alias(tmp_path):
    assert main(["init", "static-site", "site", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "site" / "index.html").is_file()
