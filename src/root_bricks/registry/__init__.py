"""Brick registry: discovery, loading, and presets."""

from __future__ import annotations

from .loader import load_brick
from .presets import BUILTIN_PRESETS
from .registry import BUILTIN_BRICKS_DIR, Registry

__all__ = ["BUILTIN_BRICKS_DIR", "BUILTIN_PRESETS", "Registry", "load_brick"]
