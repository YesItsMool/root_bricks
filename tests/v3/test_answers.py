"""Answers file tests (yaml/json/toml)."""

from __future__ import annotations

from pathlib import Path

import pytest

from root_bricks.core.answers import (
    load_answers,
    load_answers_document,
    write_answers,
)
from root_bricks.errors import ValidationError


@pytest.mark.parametrize(
    "filename,content",
    [
        ("answers.yaml", "author: Mulchand\nbackend_port: 9000\n"),
        ("answers.yml", "author: Mulchand\nbackend_port: 9000\n"),
        ("answers.json", '{"author": "Mulchand", "backend_port": 9000}'),
        ("answers.toml", 'author = "Mulchand"\nbackend_port = 9000\n'),
    ],
)
def test_flat_answers_all_formats(
    tmp_path: Path, filename: str, content: str
) -> None:
    path = tmp_path / filename
    path.write_text(content)
    assert load_answers(path) == {"author": "Mulchand", "backend_port": 9000}


def test_document_shape(tmp_path: Path) -> None:
    path = tmp_path / "answers.yaml"
    path.write_text(
        "preset: mern\n"
        "bricks: [docker]\n"
        "variables:\n"
        "  author: Mulchand\n"
    )
    document = load_answers_document(path)
    assert document.preset == "mern"
    assert document.bricks == ("docker",)
    assert document.variables == {"author": "Mulchand"}
    assert load_answers(path) == {"author": "Mulchand"}


def test_empty_file_is_empty_answers(tmp_path: Path) -> None:
    path = tmp_path / "answers.yaml"
    path.write_text("")
    assert load_answers(path) == {}


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="not found"):
        load_answers(tmp_path / "nope.yaml")


def test_unsupported_suffix(tmp_path: Path) -> None:
    path = tmp_path / "answers.ini"
    path.write_text("author=Mulchand")
    with pytest.raises(ValidationError, match="unsupported"):
        load_answers(path)


def test_non_mapping_top_level(tmp_path: Path) -> None:
    path = tmp_path / "answers.json"
    path.write_text('["just", "a", "list"]')
    with pytest.raises(ValidationError, match="mapping"):
        load_answers(path)


def test_invalid_variable_name(tmp_path: Path) -> None:
    path = tmp_path / "answers.json"
    path.write_text('{"not a name": 1}')
    with pytest.raises(ValidationError, match="identifier"):
        load_answers(path)


def test_malformed_yaml(tmp_path: Path) -> None:
    path = tmp_path / "answers.yaml"
    path.write_text("author: [unclosed\n")
    with pytest.raises(ValidationError, match="could not parse"):
        load_answers(path)


@pytest.mark.parametrize("filename", ["a.yaml", "a.json", "a.toml"])
def test_write_then_load_round_trip(tmp_path: Path, filename: str) -> None:
    path = tmp_path / filename
    write_answers(
        path,
        {"author": "Mulchand", "backend_port": 9000, "debug": True},
        preset="mern",
        bricks=("docker",),
    )
    document = load_answers_document(path)
    assert document.preset == "mern"
    assert document.bricks == ("docker",)
    assert document.variables == {
        "author": "Mulchand",
        "backend_port": 9000,
        "debug": True,
    }
