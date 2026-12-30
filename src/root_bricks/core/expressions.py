"""Safe evaluator for ``when`` expressions in brick.toml conditional files.

Grammar (nothing else is accepted):

- names resolved from the render context (``bricks``, ``backend_port``, ...)
- string / number / bool / None literals
- ``in`` / ``not in`` (membership, e.g. ``'mongodb' in bricks``)
- ``==`` / ``!=`` / ``<`` / ``<=`` / ``>`` / ``>=``
- ``and`` / ``or`` / ``not`` and parentheses
- list/tuple/set literals of literals, for ``backend_port in [8000, 5000]``

Implemented with :mod:`ast`; ``eval`` is never used. Anything outside the
grammar raises :class:`~root_bricks.errors.ValidationError`.
"""

from __future__ import annotations

import ast
from typing import Any

from ..errors import ValidationError

__all__ = ["evaluate"]

_COMPARE_OPS: dict[type[ast.cmpop], str] = {
    ast.Eq: "==",
    ast.NotEq: "!=",
    ast.Lt: "<",
    ast.LtE: "<=",
    ast.Gt: ">",
    ast.GtE: ">=",
    ast.In: "in",
    ast.NotIn: "not in",
}


def evaluate(expr: str, context: dict[str, Any] | Any) -> bool:
    """Evaluate ``expr`` against ``context`` and return a bool.

    Raises :class:`ValidationError` for syntax errors, unknown names, or
    any construct outside the supported grammar.
    """
    if not isinstance(expr, str) or not expr.strip():
        raise ValidationError(f"empty when-expression: {expr!r}")
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValidationError(f"invalid when-expression {expr!r}: {exc.msg}") from exc
    try:
        return bool(_eval_node(tree.body, context, expr))
    except ValidationError:
        raise
    except Exception as exc:  # e.g. TypeError from comparing int < str
        raise ValidationError(
            f"could not evaluate when-expression {expr!r}: {exc}"
        ) from exc


def _eval_node(node: ast.expr, context: Any, expr: str) -> Any:
    if isinstance(node, ast.BoolOp):
        values = [_eval_node(v, context, expr) for v in node.values]
        if isinstance(node.op, ast.And):
            return all(values)
        if isinstance(node.op, ast.Or):
            return any(values)
        raise _unsupported(node, expr)
    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.Not):
            return not _eval_node(node.operand, context, expr)
        if isinstance(node.op, (ast.USub, ast.UAdd)):
            operand = _eval_node(node.operand, context, expr)
            if isinstance(operand, bool) or not isinstance(operand, (int, float)):
                raise ValidationError(
                    f"unary +/- needs a number in when-expression {expr!r}"
                )
            return -operand if isinstance(node.op, ast.USub) else +operand
        raise _unsupported(node, expr)
    if isinstance(node, ast.Compare):
        left = _eval_node(node.left, context, expr)
        for op, comparator in zip(node.ops, node.comparators, strict=True):
            right = _eval_node(comparator, context, expr)
            if not _compare(op, left, right, expr):
                return False
            left = right
        return True
    if isinstance(node, ast.Name):
        try:
            return context[node.id]
        except (KeyError, TypeError):
            raise ValidationError(
                f"unknown name {node.id!r} in when-expression {expr!r}"
            ) from None
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (str, int, float, bool)) or node.value is None:
            return node.value
        raise _unsupported(node, expr)
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        items = [_eval_node(elt, context, expr) for elt in node.elts]
        if isinstance(node, ast.Tuple):
            return tuple(items)
        if isinstance(node, ast.Set):
            return set(items)
        return items
    raise _unsupported(node, expr)


def _compare(op: ast.cmpop, left: Any, right: Any, expr: str) -> bool:
    symbol = _COMPARE_OPS.get(type(op))
    if symbol is None:
        raise _unsupported(op, expr)
    if symbol == "==":
        return bool(left == right)
    if symbol == "!=":
        return bool(left != right)
    if symbol == "in":
        return bool(left in right)
    if symbol == "not in":
        return bool(left not in right)
    if symbol == "<":
        return bool(left < right)
    if symbol == "<=":
        return bool(left <= right)
    if symbol == ">":
        return bool(left > right)
    return bool(left >= right)


def _unsupported(node: ast.AST, expr: str) -> ValidationError:
    return ValidationError(
        f"unsupported {type(node).__name__} in when-expression {expr!r}; "
        "supported: names, literals, in/not in, comparisons, and/or/not"
    )
