"""Brick registry: built-in bricks + local directories + entry points.

Precedence, lowest to highest (later sources override earlier ones by
brick name, with a note recorded in :attr:`Registry.notes`):

1. built-in bricks shipped with the package,
2. ``root_bricks.bricks`` entry points (installed plugins; opt-in via
   ``include_entry_points=True`` / ``--allow-plugins``),
3. directories from ``ROOT_BRICKS_BRICK_PATHS`` (``os.pathsep`` separated),
4. directories passed explicitly to the constructor.

A brick directory argument may be a single brick (containing
``brick.toml``) or a parent directory whose immediate subdirectories are
bricks. Missing directories are skipped with a note, so a checkout
without the built-in bricks data still loads.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING, Any

from ..core.model import Brick, Preset
from ..errors import BrickNotFoundError
from .loader import load_brick
from .presets import BUILTIN_PRESETS

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

__all__ = ["BUILTIN_BRICKS_DIR", "ENV_BRICK_PATHS", "Registry"]

BUILTIN_BRICKS_DIR = Path(__file__).resolve().parent.parent / "bricks"
ENV_BRICK_PATHS = "ROOT_BRICKS_BRICK_PATHS"
ENTRY_POINT_GROUP = "root_bricks.bricks"


class Registry:
    def __init__(
        self,
        brick_dirs: Sequence[Path] = (),
        *,
        include_builtin: bool = True,
        include_entry_points: bool = False,
        include_env: bool = True,
    ) -> None:
        self._bricks: dict[str, Brick] = {}
        self._notes: list[str] = []
        if include_builtin:
            self._load_dir(BUILTIN_BRICKS_DIR, source="builtin")
        if include_entry_points:
            self._load_entry_points()
        if include_env:
            for raw in os.environ.get(ENV_BRICK_PATHS, "").split(os.pathsep):
                if raw.strip():
                    self._load_dir(Path(raw.strip()).expanduser(), source="local")
        for directory in brick_dirs:
            self._load_dir(Path(directory).expanduser(), source="local")

    # -- queries --------------------------------------------------------

    @property
    def notes(self) -> tuple[str, ...]:
        """Non-fatal load notes (overrides, skipped dirs, broken plugins)."""
        return tuple(self._notes)

    def get(self, name: str) -> Brick:
        try:
            return self._bricks[name]
        except KeyError:
            available = ", ".join(sorted(self._bricks)) or "(none)"
            raise BrickNotFoundError(
                f"brick {name!r} not found; available bricks: {available}"
            ) from None

    def all(self) -> tuple[Brick, ...]:
        return tuple(self._bricks[name] for name in sorted(self._bricks))

    def by_category(self, category: str) -> tuple[Brick, ...]:
        wanted = category.strip().lower()
        return tuple(b for b in self.all() if b.category == wanted)

    def categories(self) -> tuple[str, ...]:
        return tuple(sorted({b.category for b in self._bricks.values()}))

    def search(self, query: str) -> tuple[Brick, ...]:
        needle = query.strip().lower()
        if not needle:
            return self.all()
        return tuple(
            brick
            for brick in self.all()
            if needle in brick.name.lower()
            or needle in brick.description.lower()
            or needle in brick.category.lower()
            or any(needle in tag.lower() for tag in brick.tags)
            or any(needle in cap.lower() for cap in brick.provides)
        )

    def presets(self) -> tuple[Preset, ...]:
        return BUILTIN_PRESETS

    def get_preset(self, name: str) -> Preset:
        for preset in BUILTIN_PRESETS:
            if preset.name == name:
                return preset
        available = ", ".join(p.name for p in BUILTIN_PRESETS)
        raise BrickNotFoundError(
            f"preset {name!r} not found; available presets: {available}"
        )

    def __contains__(self, name: object) -> bool:
        return name in self._bricks

    def __len__(self) -> int:
        return len(self._bricks)

    def __iter__(self) -> Iterator[Brick]:
        return iter(self.all())

    # -- loading --------------------------------------------------------

    def _register(self, brick: Brick) -> None:
        existing = self._bricks.get(brick.name)
        if existing is not None:
            self._notes.append(
                f"brick {brick.name!r} from {brick.source} ({brick.path}) "
                f"overrides {existing.source} version ({existing.path})"
            )
        self._bricks[brick.name] = brick

    def _load_dir(self, directory: Path, *, source: str) -> None:
        if not directory.is_dir():
            self._notes.append(f"brick directory not found, skipped: {directory}")
            return
        if (directory / "brick.toml").is_file():
            self._register(load_brick(directory, source=source))
            return
        for child in sorted(p for p in directory.iterdir() if p.is_dir()):
            if (child / "brick.toml").is_file():
                self._register(load_brick(child, source=source))

    def _load_entry_points(self) -> None:
        try:
            entry_points: Iterable[Any] = metadata.entry_points(
                group=ENTRY_POINT_GROUP
            )
        except Exception as exc:  # broken distribution metadata
            self._notes.append(f"could not read entry points: {exc}")
            return
        for entry_point in entry_points:
            try:
                loaded = entry_point.load()
            except Exception as exc:
                self._notes.append(
                    f"entry point {entry_point.name!r} failed to load: {exc}"
                )
                continue
            try:
                self._register_plugin_value(loaded, entry_point.name)
            except Exception as exc:
                self._notes.append(
                    f"entry point {entry_point.name!r} is not a brick source: {exc}"
                )

    def _register_plugin_value(self, loaded: Any, ep_name: str) -> None:
        """Entry points load to a Brick, a Path, or an iterable of those."""
        if isinstance(loaded, Brick):
            self._register(loaded)
            return
        if isinstance(loaded, (str, Path)):
            self._load_dir(Path(loaded).expanduser(), source="plugin")
            return
        if isinstance(loaded, Iterable):
            for item in loaded:
                self._register_plugin_value(item, ep_name)
            return
        raise TypeError(
            f"expected Brick, Path, or iterable thereof, got {type(loaded).__name__}"
        )
