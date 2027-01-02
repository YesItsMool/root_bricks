"""Registry + brick.toml loader tests."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest

from root_bricks.errors import BrickNotFoundError, ValidationError
from root_bricks.registry import Registry
from root_bricks.registry.loader import load_brick


class TestLoader:
    def test_loads_full_schema(
        self, make_brick: Callable, bricks_root: Path
    ) -> None:
        brick_dir = make_brick(
            "fastapi",
            category="backend",
            requires=("base",),
            conflicts=("express",),
            provides=("backend",),
            exclusive=("backend",),
            tags=("api",),
            variables=[{"name": "backend_port", "type": "int", "default": 8000}],
            conditionals=[("backend/Dockerfile", "'docker' in bricks")],
            hooks={"post_apply": ["echo done"]},
        )
        brick = load_brick(brick_dir, source="local")
        assert brick.name == "fastapi"
        assert brick.requires == ("base",)
        assert brick.variables[0].default == 8000
        assert brick.conditionals[0].when == "'docker' in bricks"
        assert brick.hooks == {"post_apply": ("echo done",)}
        assert brick.source == "local"

    def test_missing_brick_toml(self, tmp_path: Path) -> None:
        with pytest.raises(ValidationError, match="no brick.toml"):
            load_brick(tmp_path)

    def test_invalid_toml(self, make_brick: Callable) -> None:
        brick_dir = make_brick("broken", toml="[brick\nname = ")
        with pytest.raises(ValidationError, match="invalid TOML"):
            load_brick(brick_dir)

    @pytest.mark.parametrize(
        "toml,fragment",
        [
            ("[brick]\nname = 'Bad Name'\nversion='1'\ncategory='base'\ndescription='d'\n", "name"),
            ("[brick]\nname='ok'\ncategory='base'\ndescription='d'\n", "version"),
            ("[brick]\nname='ok'\nversion='1'\ndescription='d'\n", "category"),
            ("[brick]\nname='ok'\nversion='1'\ncategory='base'\n", "description"),
            ("name='ok'\n", "[brick] table"),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "bogus_key = 1\n",
                "unknown keys",
            ),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "requires = 'base'\n",
                "requires",
            ),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "requires = ['ok']\n",
                "require itself",
            ),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "[[variables]]\nname='x'\n[[variables]]\nname='x'\n",
                "duplicate variable",
            ),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "[hooks]\npre_apply = ['echo hi']\n",
                "unsupported event",
            ),
            (
                "[brick]\nname='ok'\nversion='1'\ncategory='base'\ndescription='d'\n"
                "[[conditional]]\npath='../escape.txt'\nwhen='true'\n",
                "stay inside",
            ),
        ],
    )
    def test_schema_problems_listed(
        self, make_brick: Callable, toml: str, fragment: str
    ) -> None:
        brick_dir = make_brick("broken", toml=toml)
        with pytest.raises(ValidationError) as excinfo:
            load_brick(brick_dir)
        assert fragment in str(excinfo.value)

    def test_multiple_problems_collected(self, make_brick: Callable) -> None:
        brick_dir = make_brick(
            "broken", toml="[brick]\nname='ok'\nextra=1\n"
        )
        with pytest.raises(ValidationError) as excinfo:
            load_brick(brick_dir)
        assert len(excinfo.value.errors) >= 3


class TestRegistry:
    def test_all_get_categories_search(self, standard_registry: Registry) -> None:
        names = [b.name for b in standard_registry.all()]
        assert names == sorted(names)
        assert standard_registry.get("fastapi").category == "backend"
        assert {b.name for b in standard_registry.by_category("backend")} == {
            "fastapi",
            "express",
        }
        assert [b.name for b in standard_registry.search("python")] == ["fastapi"]
        assert standard_registry.search("") == standard_registry.all()
        assert "fastapi" in standard_registry
        assert len(standard_registry) == 6

    def test_get_unknown_lists_available(self, standard_registry: Registry) -> None:
        with pytest.raises(BrickNotFoundError, match="available bricks"):
            standard_registry.get("django")

    def test_missing_builtin_dir_does_not_crash(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        import root_bricks.registry.registry as registry_module

        monkeypatch.setattr(
            registry_module, "BUILTIN_BRICKS_DIR", tmp_path / "does-not-exist"
        )
        registry = Registry(include_entry_points=False, include_env=False)
        assert registry.all() == ()
        assert any("not found" in note for note in registry.notes)

    def test_single_brick_dir_and_parent_dir(
        self, make_brick: Callable, bricks_root: Path
    ) -> None:
        single = make_brick("solo")
        by_single = Registry(
            [single],
            include_builtin=False,
            include_entry_points=False,
            include_env=False,
        )
        assert [b.name for b in by_single.all()] == ["solo"]
        by_parent = Registry(
            [bricks_root],
            include_builtin=False,
            include_entry_points=False,
            include_env=False,
        )
        assert [b.name for b in by_parent.all()] == ["solo"]

    def test_local_overrides_builtin_with_note(
        self, make_brick: Callable, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import root_bricks.registry.registry as registry_module

        builtin_root = tmp_path / "builtin"
        local_root = tmp_path / "local"
        make_brick("base", root=builtin_root, version="1.0.0")
        make_brick("base", root=local_root, version="2.0.0")
        monkeypatch.setattr(registry_module, "BUILTIN_BRICKS_DIR", builtin_root)
        registry = Registry(
            [local_root], include_entry_points=False, include_env=False
        )
        brick = registry.get("base")
        assert brick.version == "2.0.0"
        assert brick.source == "local"
        assert any("overrides" in note for note in registry.notes)

    def test_env_brick_paths(
        self,
        make_brick: Callable,
        bricks_root: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        make_brick("from-env")
        monkeypatch.setenv(
            "ROOT_BRICKS_BRICK_PATHS",
            os.pathsep.join([str(bricks_root), "/nonexistent/path"]),
        )
        registry = Registry(include_builtin=False, include_entry_points=False)
        assert "from-env" in registry
        assert any("not found" in note for note in registry.notes)

    def test_entry_points(
        self,
        make_brick: Callable,
        bricks_root: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        make_brick("plugin-brick")
        from root_bricks.core.model import Brick

        direct = Brick(
            name="direct-brick",
            version="0.1",
            category="base",
            description="d",
            path=bricks_root,
            source="plugin",
        )

        class FakeEntryPoint:
            def __init__(self, name: str, value: object) -> None:
                self.name = name
                self._value = value

            def load(self) -> object:
                if isinstance(self._value, Exception):
                    raise self._value
                return self._value

        fakes = [
            FakeEntryPoint("paths", [bricks_root / "plugin-brick"]),
            FakeEntryPoint("direct", direct),
            FakeEntryPoint("broken", RuntimeError("boom")),
        ]
        monkeypatch.setattr(
            "root_bricks.registry.registry.metadata.entry_points",
            lambda group: fakes,
        )
        registry = Registry(
            include_builtin=False,
            include_entry_points=True,
            include_env=False,
        )
        assert "plugin-brick" in registry
        assert registry.get("plugin-brick").source == "plugin"
        assert "direct-brick" in registry
        assert any("broken" in note for note in registry.notes)

    def test_entry_points_disabled_by_default(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def should_not_be_called(group: str) -> object:
            raise AssertionError(f"entry_points({group!r}) must not be called by default")

        monkeypatch.setattr(
            "root_bricks.registry.registry.metadata.entry_points",
            should_not_be_called,
        )
        registry = Registry(include_builtin=False, include_env=False)
        assert registry.all() == ()

    def test_presets(self, standard_registry: Registry) -> None:
        presets = {p.name: p for p in standard_registry.presets()}
        assert set(presets) == {
            "mern",
            "fastapi-react-postgres",
            "fastapi-api",
            "express-api",
            "django-react-postgres",
            "django-api",
            "flask-react",
            "flask-api",
            "nestjs-nextjs",
            "nestjs-vue",
            "nestjs-api",
            "nestjs-mongodb",
            "django-react-mysql",
            "fastapi-sqlite-redis",
            "django-sqlite",
            "flask-sqlite",
            "express-postgres",
            "express-sqlite",
            "ml-pipeline",
            "pytorch-starter",
            "mlops-platform",
            "mlops-api",
            "ai-rag-api",
            "ai-rag-fullstack",
        }
        assert presets["mern"].bricks == (
            "base",
            "express",
            "react-vite",
            "mongodb",
            "docker",
            "github-actions-ci",
            "testing",
        )
        assert presets["mern"].variables["backend_port"] == 5000
        assert presets["fastapi-api"].variables["backend_port"] == 8000
        assert standard_registry.get_preset("express-api").name == "express-api"
        with pytest.raises(BrickNotFoundError, match="available presets"):
            standard_registry.get_preset("django-vue")
