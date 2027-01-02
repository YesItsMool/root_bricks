"""Renderer + filters tests."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from root_bricks.errors import RenderError
from root_bricks.registry import Registry
from root_bricks.render import Renderer
from root_bricks.render.filters import (
    camel_case,
    json_escape,
    kebab_case,
    pascal_case,
    slugify,
    snake_case,
    upper_first,
)

CONTEXT = {
    "project_name": "My Cool App",
    "project_slug": "my-cool-app",
    "package_name": "my_cool_app",
    "bricks": frozenset({"base", "fastapi"}),
}


class TestFilters:
    @pytest.mark.parametrize(
        "value,expected",
        [
            ("My Cool App!", "my-cool-app"),
            ("my_cool_app", "my-cool-app"),
            ("MyCoolApp", "my-cool-app"),
            ("HTTPServer", "http-server"),
            ("already-slug", "already-slug"),
        ],
    )
    def test_slugify_and_kebab(self, value: str, expected: str) -> None:
        assert slugify(value) == expected
        assert kebab_case(value) == expected

    def test_snake_pascal_camel(self) -> None:
        assert snake_case("MyCoolApp") == "my_cool_app"
        assert pascal_case("my-cool_app") == "MyCoolApp"
        assert camel_case("my-cool_app") == "myCoolApp"
        assert camel_case("") == ""

    def test_upper_first(self) -> None:
        assert upper_first("hello world") == "Hello world"
        assert upper_first("") == ""

    def test_json_escape(self) -> None:
        assert json_escape('say "hi"\n') == 'say \\"hi\\"\\n'


def _render_one(
    make_brick: Callable, make_registry: Callable, **kwargs
) -> dict[str, bytes]:
    make_brick("demo", **kwargs)
    registry: Registry = make_registry()
    files = Renderer().render_brick(registry.get("demo"), CONTEXT)
    return {f.path: f.content for f in files}


class TestRenderer:
    def test_j2_rendered_and_suffix_stripped(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={"README.md.j2": "# {{ project_name }}\n"},
        )
        assert out == {"README.md": b"# My Cool App\n"}

    def test_plain_file_copied_verbatim(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={"raw.txt": "{{ not_rendered }}\n"},
        )
        assert out["raw.txt"] == b"{{ not_rendered }}\n"

    def test_binary_passthrough(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        blob = bytes(range(256))
        out = _render_one(make_brick, make_registry, files={"img/logo.bin": blob})
        assert out["img/logo.bin"] == blob

    def test_filename_templating(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={"{{ package_name }}/__init__.py.j2": "# pkg\n"},
        )
        assert list(out) == ["my_cool_app/__init__.py"]

    def test_unsafe_filename_rejected(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick("demo", files={"{{ evil }}/x.txt": "x"})
        registry = make_registry()
        with pytest.raises(RenderError, match="unsafe"):
            Renderer().render_brick(
                registry.get("demo"), {**CONTEXT, "evil": ".."}
            )

    def test_strict_undefined(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick("demo", files={"a.txt.j2": "{{ typo_variable }}\n"})
        registry = make_registry()
        with pytest.raises(RenderError, match="typo_variable"):
            Renderer().render_brick(registry.get("demo"), CONTEXT)

    def test_non_strict_renders_empty(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick("demo", files={"a.txt.j2": "[{{ missing }}]\n"})
        registry = make_registry()
        files = Renderer(strict=False).render_brick(registry.get("demo"), CONTEXT)
        assert files[0].content == b"[]\n"

    def test_filters_available_in_templates(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={
                "a.txt.j2": "{{ project_name | slugify }} "
                "{{ project_slug | pascal_case }}\n"
            },
        )
        assert out["a.txt"] == b"my-cool-app MyCoolApp\n"

    def test_conditional_files(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            conditionals=[
                ("db/mongo.js", "'mongodb' in bricks"),
                ("db/pg.sql", "'fastapi' in bricks"),
            ],
            files={"db/mongo.js": "// mongo\n", "db/pg.sql": "-- pg\n"},
        )
        assert list(out) == ["db/pg.sql"]

    def test_conditional_glob(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            conditionals=[("frontend/*", "'react-vite' in bricks")],
            files={"frontend/app.js": "x\n", "keep.txt": "y\n"},
        )
        assert list(out) == ["keep.txt"]

    def test_bad_conditional_expression(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick(
            "demo",
            conditionals=[("a.txt", "__import__('os')")],
            files={"a.txt": "x"},
        )
        registry = make_registry()
        with pytest.raises(RenderError, match="conditional"):
            Renderer().render_brick(registry.get("demo"), CONTEXT)

    def test_gitkeep_skipped(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={"empty/.gitkeep": "", "empty/real.txt": "x"},
        )
        assert list(out) == ["empty/real.txt"]

    def test_executable_detection(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick(
            "demo",
            files={
                "scripts/run.py": "print(1)\n",
                "setup.sh": "#!/bin/sh\n",
                "plain.txt": "x\n",
            },
        )
        registry = make_registry()
        files = {
            f.path: f.executable
            for f in Renderer().render_brick(registry.get("demo"), CONTEXT)
        }
        assert files == {
            "plain.txt": False,
            "scripts/run.py": True,
            "setup.sh": True,
        }

    def test_crlf_normalized_to_lf(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        out = _render_one(
            make_brick,
            make_registry,
            files={"a.txt.j2": b"one\r\ntwo\r\n"},
        )
        assert out["a.txt"] == b"one\ntwo\n"

    def test_missing_files_dir_renders_empty(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick("meta", write_files_dir=False)
        registry = make_registry()
        assert Renderer().render_brick(registry.get("meta"), CONTEXT) == []

    def test_output_sorted(
        self, make_brick: Callable, make_registry: Callable
    ) -> None:
        make_brick("demo", files={"b.txt": "b", "a.txt": "a", "c/x.txt": "x"})
        registry = make_registry()
        paths = [
            f.path for f in Renderer().render_brick(registry.get("demo"), CONTEXT)
        ]
        assert paths == sorted(paths)

    def test_symlink_escape_rejected(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        brick_dir = make_brick("demo", files={"ok.txt": "ok"})
        outside = tmp_path / "outside.txt"
        outside.write_text("secret")
        try:
            (brick_dir / "files" / "link.txt").symlink_to(outside)
        except OSError:
            pytest.skip("symlinks not supported here")
        registry = make_registry()
        with pytest.raises(RenderError, match="escapes"):
            Renderer().render_brick(registry.get("demo"), CONTEXT)
