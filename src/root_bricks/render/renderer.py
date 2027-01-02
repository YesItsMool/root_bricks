"""Jinja2 renderer for brick file trees.

Rules (interface contract):

- walk ``brick.files_dir``; ``*.j2`` files are Jinja2-rendered with the
  suffix stripped, everything else is copied byte-for-byte (binary safe);
- ``{{ var }}`` segments in any path component are rendered with the same
  context (filename templating);
- conditional files from brick.toml are included only when their ``when``
  expression is true for the output path;
- ``StrictUndefined`` by default: a typo'd variable fails loudly;
- rendered text keeps its trailing newline and uses LF only;
- ``.gitkeep`` placeholders are not emitted;
- files under a ``scripts/`` directory, ``*.sh`` files, and files already
  executable on disk are marked executable.
"""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from jinja2 import Environment, StrictUndefined, Undefined
from jinja2.exceptions import TemplateError

from ..core.expressions import evaluate
from ..errors import RenderError, ValidationError
from .filters import FILTERS

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ..core.model import Brick

__all__ = ["RenderedFile", "Renderer"]


@dataclass(frozen=True)
class RenderedFile:
    path: str  # output posix path, relative to target root
    content: bytes
    source_brick: str
    executable: bool = False


class Renderer:
    def __init__(self, *, strict: bool = True) -> None:
        self.strict = strict
        self._env = Environment(
            undefined=StrictUndefined if strict else Undefined,
            keep_trailing_newline=True,
            newline_sequence="\n",
            autoescape=False,
        )
        self._env.filters.update(FILTERS)

    # -- public ---------------------------------------------------------

    def render_brick(
        self, brick: Brick, context: Mapping[str, Any]
    ) -> list[RenderedFile]:
        """Render every (non-excluded) file of ``brick`` against ``context``."""
        files_dir = brick.files_dir
        if not files_dir.is_dir():
            return []
        rendered: list[RenderedFile] = []
        for source in sorted(p for p in files_dir.rglob("*") if p.is_file()):
            self._check_within(source, files_dir, brick)
            rel = source.relative_to(files_dir)
            output_path = self._render_path(rel, brick, context)
            if output_path is None:  # .gitkeep placeholder
                continue
            if not self._conditionals_allow(brick, output_path, context):
                continue
            content = self._render_content(source, rel, brick, context)
            rendered.append(
                RenderedFile(
                    path=output_path,
                    content=content,
                    source_brick=brick.name,
                    executable=self._is_executable(source, output_path),
                )
            )
        rendered.sort(key=lambda item: item.path)
        return rendered

    def render_string(
        self, template: str, context: Mapping[str, Any], *, what: str = "template"
    ) -> str:
        """Render an inline template string (used for filenames)."""
        try:
            return self._env.from_string(template).render(dict(context))
        except TemplateError as exc:
            raise RenderError(f"failed to render {what}: {exc}") from exc

    # -- internals ------------------------------------------------------

    def _render_content(
        self,
        source: Path,
        rel: Path,
        brick: Brick,
        context: Mapping[str, Any],
    ) -> bytes:
        raw = source.read_bytes()
        if not source.name.endswith(".j2"):
            return raw
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RenderError(
                f"brick {brick.name!r}: template {rel.as_posix()!r} is not "
                f"valid UTF-8: {exc}"
            ) from exc
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        rendered = self.render_string(
            text, context, what=f"{brick.name}:{rel.as_posix()}"
        )
        return rendered.encode("utf-8")

    def _render_path(
        self, rel: Path, brick: Brick, context: Mapping[str, Any]
    ) -> str | None:
        parts = list(rel.parts)
        if parts and parts[-1].endswith(".j2"):
            parts[-1] = parts[-1][: -len(".j2")]
        if parts and parts[-1] == ".gitkeep":
            return None
        rendered_parts: list[str] = []
        for part in parts:
            if "{{" in part or "{%" in part:
                part = self.render_string(
                    part,
                    context,
                    what=f"filename {rel.as_posix()!r} of brick {brick.name!r}",
                )
            # A rendered component may legitimately contain separators
            # (e.g. {{ package_path }}); validate each resulting segment.
            from ..core.paths import validate_path_segment

            for segment in part.replace("\\", "/").split("/"):
                problem = validate_path_segment(segment)
                if problem is not None:
                    raise RenderError(
                        f"brick {brick.name!r}: file {rel.as_posix()!r} renders "
                        f"to unsafe {problem}"
                    )
                rendered_parts.append(segment)
        if rendered_parts[-1] == ".gitkeep":
            return None
        return "/".join(rendered_parts)

    def _conditionals_allow(
        self, brick: Brick, output_path: str, context: Mapping[str, Any]
    ) -> bool:
        for cond in brick.conditionals:
            if fnmatch.fnmatchcase(output_path, cond.path):
                try:
                    if not evaluate(cond.when, dict(context)):
                        return False
                except ValidationError as exc:
                    raise RenderError(
                        f"brick {brick.name!r}: conditional for {cond.path!r}: {exc}"
                    ) from exc
        return True

    @staticmethod
    def _is_executable(source: Path, output_path: str) -> bool:
        lower = output_path.lower()
        if lower.endswith((".ps1", ".bat", ".cmd")):
            return False
        parts = output_path.split("/")
        if "scripts" in parts[:-1] or lower.endswith(".sh"):
            return True
        return bool(source.stat().st_mode & 0o111)

    @staticmethod
    def _check_within(source: Path, files_dir: Path, brick: Brick) -> None:
        try:
            source.resolve().relative_to(files_dir.resolve())
        except ValueError:
            raise RenderError(
                f"brick {brick.name!r}: file {source} escapes the brick "
                "files/ directory (symlink?)"
            ) from None

    # Kept for callers that prefer an env handle for custom filters.
    @property
    def environment(self) -> Environment:
        return self._env

