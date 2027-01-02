"""Interactive prompting for brick variables.

The input/output functions are injectable so tests (and the CLI's JSON
mode, which must keep stdout clean) can drive prompts without a terminal.
Parsing is deliberately forgiving — ``y``/``yes``/``true`` for booleans,
choice by name or 1-based number — and invalid answers re-prompt with an
explanation instead of aborting the whole create.
"""

from __future__ import annotations

import builtins
import getpass
import re
from collections.abc import Callable, Mapping, Sequence
from typing import Any, Protocol

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

_TRUE = frozenset({"y", "yes", "true", "1", "on"})
_FALSE = frozenset({"n", "no", "false", "0", "off"})


class VariableLike(Protocol):
    """Structural type of ``root_bricks.core.model.Variable``."""

    name: str
    type: str
    default: Any
    required: bool
    choices: tuple[str, ...]
    pattern: str | None
    minimum: float | None
    maximum: float | None
    prompt: str
    description: str
    secret: bool


def _label(variable: VariableLike) -> str:
    if variable.prompt:
        return variable.prompt
    if variable.description:
        return variable.description
    return variable.name.replace("_", " ").capitalize()


def _hint(variable: VariableLike) -> str:
    parts: list[str] = []
    if variable.type == "bool":
        parts.append("y/n")
    elif variable.type == "choice" and variable.choices:
        parts.append("/".join(variable.choices))
    if variable.default is not None and not variable.secret:
        default = variable.default
        if isinstance(default, bool):
            default = "y" if default else "n"
        parts.append(f"default: {default}")
    elif variable.required:
        parts.append("required")
    return f" [{', '.join(parts)}]" if parts else ""


def parse_value(variable: VariableLike, raw: str) -> Any:
    """Parse one raw answer for ``variable``; raise ValueError if invalid.

    If the variable object provides its own ``validate`` method (the real
    ``core.model.Variable`` does), the parsed value is passed through it so
    pattern/bounds/choice rules live in exactly one place.
    """
    text = raw.strip()
    value: Any
    if variable.type == "bool":
        lowered = text.lower()
        if lowered in _TRUE:
            value = True
        elif lowered in _FALSE:
            value = False
        else:
            raise ValueError(f"expected yes or no, got {raw!r}")
    elif variable.type == "int":
        try:
            value = int(text, 10)
        except ValueError:
            raise ValueError(f"expected an integer, got {raw!r}") from None
    elif variable.type == "float":
        try:
            value = float(text)
        except ValueError:
            raise ValueError(f"expected a number, got {raw!r}") from None
    elif variable.type == "choice":
        value = _parse_choice(variable, text, raw)
    else:  # "str" and anything unexpected is treated as text
        value = text

    validate = getattr(variable, "validate", None)
    if callable(validate):
        try:
            return validate(value)
        except Exception as exc:  # ValidationError or ValueError from core
            raise ValueError(str(exc)) from exc
    _check_constraints(variable, value)
    return value


def _parse_choice(variable: VariableLike, text: str, raw: str) -> str:
    choices = variable.choices
    if text in choices:
        return text
    for choice in choices:
        if choice.lower() == text.lower():
            return choice
    if text.isdigit():
        index = int(text)
        if 1 <= index <= len(choices):
            return choices[index - 1]
    expected = ", ".join(choices) if choices else "(no choices defined)"
    raise ValueError(f"expected one of {expected}, got {raw!r}")


def _check_constraints(variable: VariableLike, value: Any) -> None:
    """Pattern/bounds checks for variable objects without ``validate``."""
    if (
        variable.pattern
        and isinstance(value, str)
        and re.fullmatch(variable.pattern, value) is None
    ):
        raise ValueError(f"{value!r} does not match pattern {variable.pattern!r}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if variable.minimum is not None and value < variable.minimum:
            raise ValueError(f"must be at least {variable.minimum:g}")
        if variable.maximum is not None and value > variable.maximum:
            raise ValueError(f"must be at most {variable.maximum:g}")


def prompt_for_variables(
    variables: Sequence[VariableLike],
    provided: Mapping[str, Any],
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> dict[str, Any]:
    """Prompt for every variable not already in ``provided``.

    Returns a new dict: ``provided`` plus the answers.  Empty answers take
    the variable's default; optional variables without a default are left
    unset.  Secret variables are read with :func:`getpass.getpass` when the
    real terminal input is in use.  ``EOFError``/``KeyboardInterrupt`` from
    the input function propagate so the CLI can report cancellation.
    """
    result: dict[str, Any] = dict(provided)
    for variable in variables:
        if variable.name in result:
            continue
        question = f"{_label(variable)}{_hint(variable)}: "
        while True:
            if variable.secret and input_fn is builtins.input:
                raw = getpass.getpass(question)
            else:
                raw = input_fn(question)
            if not raw.strip():
                if variable.default is not None:
                    result[variable.name] = _validated_default(variable)
                    break
                if variable.required:
                    output_fn(f"  {_label(variable)} is required — please enter a value.")
                    continue
                break  # optional, no default: leave unset
            try:
                result[variable.name] = parse_value(variable, raw)
            except ValueError as exc:
                output_fn(f"  Invalid value: {exc}. Try again.")
                continue
            break
    return result


def _validated_default(variable: VariableLike) -> Any:
    validate = getattr(variable, "validate", None)
    if callable(validate):
        try:
            return validate(variable.default)
        except Exception:
            return variable.default
    return variable.default


def prompt_text(
    label: str,
    default: str = "",
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
    *,
    required: bool = False,
) -> str:
    """Prompt for a free-text value, re-prompting while required+empty."""
    suffix = f" [{default}]" if default else ""
    while True:
        answer = input_fn(f"{label}{suffix}: ").strip()
        if answer:
            return answer
        if default:
            return default
        if not required:
            return ""
        output_fn(f"  {label} is required — please enter a value.")


def prompt_confirm(
    label: str,
    default: bool = False,
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> bool:
    """Prompt for a yes/no answer."""
    hint = "Y/n" if default else "y/N"
    while True:
        answer = input_fn(f"{label} [{hint}]: ").strip().lower()
        if not answer:
            return default
        if answer in _TRUE:
            return True
        if answer in _FALSE:
            return False
        output_fn("  Please answer yes or no.")


def prompt_choice(
    label: str,
    choices: Sequence[str],
    default: str | None = None,
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
) -> str:
    """Show a numbered list and prompt for one of ``choices`` by name/number."""
    for index, choice in enumerate(choices, start=1):
        marker = " (default)" if choice == default else ""
        output_fn(f"  {index}. {choice}{marker}")
    suffix = f" [{default}]" if default else ""
    while True:
        answer = input_fn(f"{label}{suffix}: ").strip()
        if not answer and default is not None:
            return default
        if answer in choices:
            return answer
        for choice in choices:
            if choice.lower() == answer.lower():
                return choice
        if answer.isdigit() and 1 <= int(answer) <= len(choices):
            return choices[int(answer) - 1]
        output_fn(f"  Please choose one of: {', '.join(choices)}.")
