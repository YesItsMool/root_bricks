"""Tests for cli.config: paths, TOML roundtrip, validation."""

import os

import pytest

from root_bricks.cli import config as config_module
from root_bricks.cli.config import (
    ConfigError,
    config_path,
    format_config_value,
    load_config,
    parse_config_value,
    save_config,
)


def test_config_path_env_override(tmp_path):
    target = tmp_path / "elsewhere.toml"
    assert config_path({"ROOT_BRICKS_CONFIG": str(target)}) == target


def test_config_path_xdg(monkeypatch):
    from pathlib import PurePosixPath

    class _FakePosixPath(PurePosixPath):
        def expanduser(self):
            return self

    monkeypatch.setattr(config_module.os, "name", "posix")
    monkeypatch.setattr(config_module, "Path", _FakePosixPath)
    env = {"XDG_CONFIG_HOME": "/home/test/.config"}
    expected = PurePosixPath("/home/test/.config/root-bricks/config.toml")
    assert config_path(env) == expected


def test_config_path_windows_appdata(monkeypatch):
    # Path() cannot construct a WindowsPath on POSIX, so swap in
    # PurePosixPath to exercise the %APPDATA% branch logic.
    from pathlib import PurePosixPath

    monkeypatch.setattr(config_module.os, "name", "nt")
    monkeypatch.setattr(config_module, "Path", PurePosixPath)
    env = {"APPDATA": "/Users/test/AppData/Roaming"}
    expected = PurePosixPath("/Users/test/AppData/Roaming/root-bricks/config.toml")
    assert config_path(env) == expected


def test_roundtrip_all_keys(tmp_path):
    path = tmp_path / "nested" / "config.toml"
    data = {
        "author": 'Mulchand "Mool" \\ Chandravanshi',
        "license": "Apache-2.0",
        "default_preset": "fastapi-api",
        "brick_paths": ["/home/user/bricks", "C:\\bricks\\local"],
    }
    assert save_config(data, path) == path
    assert load_config(path) == data
    text = path.read_text(encoding="utf-8")
    assert text.index("author") < text.index("license") < text.index("brick_paths")


def test_roundtrip_unicode_and_unknown_keys(tmp_path):
    path = tmp_path / "config.toml"
    save_config({"author": "मूलचंद", "future_key": "kept"}, path)
    loaded = load_config(path)
    assert loaded["author"] == "मूलचंद"
    assert loaded["future_key"] == "kept"


def test_load_missing_file_is_empty(tmp_path):
    assert load_config(tmp_path / "nope.toml") == {}


def test_load_invalid_toml_raises(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("author = [unclosed", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path)


def test_load_wrong_types_raise(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text("author = 42\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="author"):
        load_config(path)
    path.write_text("brick_paths = [1, 2]\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="brick_paths"):
        load_config(path)


def test_brick_paths_single_string_tolerated(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text('brick_paths = "/opt/bricks"\n', encoding="utf-8")
    assert load_config(path) == {"brick_paths": ["/opt/bricks"]}


def test_env_override_drives_load_and_save(tmp_path, monkeypatch):
    path = tmp_path / "cfg" / "config.toml"
    monkeypatch.setenv("ROOT_BRICKS_CONFIG", str(path))
    save_config({"author": "Tester"})
    assert path.is_file()
    assert load_config() == {"author": "Tester"}


def test_parse_config_value():
    assert parse_config_value("author", "Mulchand") == "Mulchand"
    raw = os.pathsep.join(["/a/bricks", "/b/bricks"])
    assert parse_config_value("brick_paths", raw) == ["/a/bricks", "/b/bricks"]
    assert parse_config_value("brick_paths", "/a, /b") == ["/a", "/b"]
    with pytest.raises(ConfigError, match="Unknown config key"):
        parse_config_value("nope", "x")


def test_format_config_value():
    assert format_config_value("MIT") == "MIT"
    assert format_config_value(["/a", "/b"]) == os.pathsep.join(["/a", "/b"])
    assert format_config_value(True) == "true"
