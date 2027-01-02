"""Model + errors tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from root_bricks.core.model import Brick, Preset, ProjectSpec, Variable
from root_bricks.errors import (
    ApplyError,
    BrickNotFoundError,
    ConflictError,
    RenderError,
    RootBricksError,
    UsageError,
    ValidationError,
)


class TestErrors:
    def test_exit_codes(self) -> None:
        assert RootBricksError.exit_code == 1
        assert UsageError.exit_code == 2
        assert ValidationError.exit_code == 3
        assert ConflictError.exit_code == 4
        assert BrickNotFoundError.exit_code == 1
        assert ApplyError.exit_code == 1
        assert RenderError.exit_code == 1

    def test_validation_error_carries_errors(self) -> None:
        err = ValidationError(errors=["one", "two"])
        assert err.errors == ["one", "two"]
        assert "one" in str(err) and "two" in str(err)

    def test_validation_error_message_prepended(self) -> None:
        err = ValidationError("headline", errors=["detail"])
        assert err.errors == ["headline", "detail"]


class TestVariable:
    def test_int_coercion_from_string(self) -> None:
        var = Variable(name="port", type="int", default=8000)
        assert var.validate("9000") == 9000
        assert var.validate(9000.0) == 9000

    def test_bool_coercion(self) -> None:
        var = Variable(name="debug", type="bool", default=False)
        assert var.validate("true") is True
        assert var.validate("off") is False
        assert var.validate(1) is True
        with pytest.raises(ValidationError):
            var.validate("maybe")

    def test_bool_is_not_an_int(self) -> None:
        var = Variable(name="port", type="int")
        with pytest.raises(ValidationError):
            var.validate(True)

    def test_float_coercion(self) -> None:
        var = Variable(name="ratio", type="float")
        assert var.validate("1.5") == 1.5
        assert var.validate(2) == 2.0
        with pytest.raises(ValidationError):
            var.validate("abc")

    def test_choice_validation(self) -> None:
        var = Variable(
            name="license", type="choice", choices=("MIT", "GPL-3.0"), default="MIT"
        )
        assert var.validate("GPL-3.0") == "GPL-3.0"
        with pytest.raises(ValidationError, match="not one of"):
            var.validate("BSD")

    def test_pattern_fullmatch(self) -> None:
        var = Variable(name="slug", pattern=r"[a-z][a-z0-9-]*")
        assert var.validate("my-app") == "my-app"
        with pytest.raises(ValidationError, match="pattern"):
            var.validate("My App")

    def test_numeric_bounds(self) -> None:
        var = Variable(name="port", type="int", minimum=1, maximum=65535)
        with pytest.raises(ValidationError, match="below minimum"):
            var.validate(0)
        with pytest.raises(ValidationError, match="above maximum"):
            var.validate(70000)

    def test_required_none_rejected_optional_none_ok(self) -> None:
        with pytest.raises(ValidationError, match="required"):
            Variable(name="x", required=True).validate(None)
        assert Variable(name="x").validate(None) is None

    def test_invalid_default_fails_at_construction(self) -> None:
        with pytest.raises(ValidationError):
            Variable(name="port", type="int", default="not-a-number")
        with pytest.raises(ValidationError):
            Variable(name="license", type="choice", choices=("MIT",), default="BSD")

    def test_default_is_coerced(self) -> None:
        assert Variable(name="port", type="int", default="8000").default == 8000

    def test_choice_requires_choices(self) -> None:
        with pytest.raises(ValidationError, match="requires choices"):
            Variable(name="license", type="choice")

    def test_bad_name_rejected(self) -> None:
        with pytest.raises(ValidationError, match="identifier"):
            Variable(name="not a name")

    def test_from_dict_round_trip(self) -> None:
        var = Variable(
            name="port",
            type="int",
            default=8000,
            minimum=1,
            maximum=65535,
            prompt="Port",
            secret=True,
        )
        clone = Variable.from_dict(var.to_dict())
        assert clone == var

    def test_from_dict_unknown_key(self) -> None:
        with pytest.raises(ValidationError, match="unknown keys"):
            Variable.from_dict({"name": "x", "bogus": 1})

    def test_from_dict_missing_name(self) -> None:
        with pytest.raises(ValidationError, match="missing"):
            Variable.from_dict({"type": "int"})

    def test_to_dict_omits_defaults(self) -> None:
        assert Variable(name="x").to_dict() == {"name": "x", "type": "str"}


class TestBrickAndPreset:
    def test_files_dir(self, tmp_path: Path) -> None:
        brick = Brick(
            name="base",
            version="1.0.0",
            category="base",
            description="d",
            path=tmp_path,
        )
        assert brick.files_dir == tmp_path / "files"
        assert brick.source == "builtin"

    def test_to_dict_has_no_path(self, tmp_path: Path) -> None:
        brick = Brick(
            name="base",
            version="1.0.0",
            category="base",
            description="d",
            path=tmp_path / "secret-location",
            variables=(Variable(name="x", default="y"),),
        )
        data = brick.to_dict()
        assert "secret-location" not in str(data)
        assert data["variables"] == [{"name": "x", "type": "str", "default": "y"}]

    def test_preset_to_dict(self) -> None:
        preset = Preset(
            name="mern",
            description="d",
            bricks=("base", "express"),
            variables={"backend_port": 5000},
        )
        assert preset.to_dict()["bricks"] == ["base", "express"]
        assert preset.to_dict()["variables"] == {"backend_port": 5000}


class TestProjectSpec:
    def test_default_target_is_cwd_over_name(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        spec = ProjectSpec(name="my-app")
        assert spec.target == tmp_path / "my-app"

    def test_explicit_target(self, tmp_path: Path) -> None:
        spec = ProjectSpec(name="my-app", target_dir=tmp_path / "elsewhere")
        assert spec.target == tmp_path / "elsewhere"

    def test_mutable_defaults_not_shared(self) -> None:
        a, b = ProjectSpec(name="a"), ProjectSpec(name="b")
        a.variables["x"] = 1
        assert b.variables == {}
