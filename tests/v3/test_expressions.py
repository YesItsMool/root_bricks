"""Safe when-expression evaluator tests."""

from __future__ import annotations

import pytest

from root_bricks.core.expressions import evaluate
from root_bricks.errors import ValidationError

CONTEXT = {
    "bricks": frozenset({"base", "fastapi", "postgres"}),
    "backend_port": 8000,
    "license": "MIT",
    "debug": True,
}


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("'postgres' in bricks", True),
        ("'mongodb' in bricks", False),
        ("'mongodb' not in bricks", True),
        ("license == 'MIT'", True),
        ("license != 'MIT'", False),
        ("backend_port == 8000", True),
        ("backend_port > 5000", True),
        ("backend_port <= 8000", True),
        ("debug", True),
        ("not debug", False),
        ("'postgres' in bricks and backend_port == 8000", True),
        ("'mongodb' in bricks or license == 'MIT'", True),
        ("('mongodb' in bricks or 'postgres' in bricks) and not debug", False),
        ("backend_port in [5000, 8000]", True),
        ("backend_port in (5000, 9000)", False),
        ("-1 < backend_port", True),
        ("license == 'MIT' == True", False),  # chained comparison semantics
    ],
)
def test_evaluate(expr: str, expected: bool) -> None:
    assert evaluate(expr, CONTEXT) is expected


@pytest.mark.parametrize(
    "expr",
    [
        "",
        "   ",
        "__import__('os')",
        "bricks.pop()",
        "license.upper() == 'MIT'",
        "unknown_name == 1",
        "backend_port + 1 == 8001",
        "license[0] == 'M'",
        "lambda: True",
        "[x for x in bricks]",
        "f'{license}' == 'MIT'",
        "license ==",
        "backend_port < 'abc'",
    ],
)
def test_rejected(expr: str) -> None:
    with pytest.raises(ValidationError):
        evaluate(expr, CONTEXT)
