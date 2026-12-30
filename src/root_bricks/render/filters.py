"""Custom Jinja2 filters available to brick templates.

All filters accept any value and stringify it first, so templates can use
them on numbers and identifiers alike.
"""

from __future__ import annotations

import json
import re
import unicodedata
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "FILTERS",
    "camel_case",
    "json_escape",
    "kebab_case",
    "pascal_case",
    "slugify",
    "snake_case",
    "upper_first",
]

_WORD_RE = re.compile(
    r"[A-Z]+(?=[A-Z][a-z])|[A-Z][a-z]+[0-9]*|[a-z]+[0-9]*"
    r"|[A-Z]+[0-9]*|[0-9]+(?:[a-z]+|[A-Z](?![a-z]))?"
)


def _words(value: Any) -> list[str]:
    """Split an identifier/phrase into lowercase words.

    Handles snake_case, kebab-case, spaces, camelCase and acronyms
    (``HTTPServer`` -> ``["http", "server"]``).
    """
    text = unicodedata.normalize("NFKD", str(value))
    text = text.encode("ascii", "ignore").decode("ascii")
    return [word.lower() for word in _WORD_RE.findall(text)]


def slugify(value: Any) -> str:
    """``"My Cool App!"`` -> ``"my-cool-app"``."""
    return "-".join(_words(value))


def kebab_case(value: Any) -> str:
    """``"MyCoolApp"`` -> ``"my-cool-app"``."""
    return "-".join(_words(value))


def snake_case(value: Any) -> str:
    """``"MyCoolApp"`` -> ``"my_cool_app"``."""
    return "_".join(_words(value))


def pascal_case(value: Any) -> str:
    """``"my-cool_app"`` -> ``"MyCoolApp"``."""
    return "".join(word.capitalize() for word in _words(value))


def camel_case(value: Any) -> str:
    """``"my-cool_app"`` -> ``"myCoolApp"``."""
    words = _words(value)
    if not words:
        return ""
    return words[0] + "".join(word.capitalize() for word in words[1:])


def upper_first(value: Any) -> str:
    """Capitalize only the first character, leaving the rest untouched."""
    text = str(value)
    return text[:1].upper() + text[1:] if text else text


def json_escape(value: Any) -> str:
    """Escape a value for embedding inside a JSON string literal.

    Returns the escaped content without surrounding quotes, so templates
    write ``"name": "{{ project_name | json_escape }}"``.
    """
    return json.dumps(str(value), ensure_ascii=False)[1:-1]


FILTERS: dict[str, Callable[..., Any]] = {
    "slugify": slugify,
    "snake_case": snake_case,
    "pascal_case": pascal_case,
    "camel_case": camel_case,
    "kebab_case": kebab_case,
    "upper_first": upper_first,
    "json_escape": json_escape,
}
