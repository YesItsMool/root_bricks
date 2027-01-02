"""Tests for cli.prompts: parsing, defaults, re-prompting, secrets."""

from dataclasses import dataclass
from typing import Any

import pytest

from root_bricks.cli.prompts import (
    parse_value,
    prompt_choice,
    prompt_confirm,
    prompt_for_variables,
    prompt_text,
)


@dataclass
class FakeVariable:
    name: str
    type: str = "str"
    default: Any = None
    required: bool = False
    choices: tuple[str, ...] = ()
    pattern: str | None = None
    minimum: float | None = None
    maximum: float | None = None
    prompt: str = ""
    description: str = ""
    secret: bool = False


def scripted(answers):
    """Return (input_fn, prompts_seen, output_lines) driven by answers."""
    iterator = iter(answers)
    prompts: list[str] = []
    output: list[str] = []

    def input_fn(prompt: str = "") -> str:
        prompts.append(prompt)
        return next(iterator)

    return input_fn, prompts, output


def test_defaults_shown_and_taken_on_empty():
    var = FakeVariable("backend_port", "int", default=8000, prompt="Backend port")
    input_fn, prompts, output = scripted([""])
    result = prompt_for_variables([var], {}, input_fn, output.append)
    assert result == {"backend_port": 8000}
    assert "Backend port" in prompts[0]
    assert "8000" in prompts[0]


def test_provided_variables_are_not_prompted():
    var = FakeVariable("author", prompt="Author")
    input_fn, prompts, output = scripted([])
    result = prompt_for_variables([var], {"author": "Mulchand"}, input_fn, output.append)
    assert result == {"author": "Mulchand"}
    assert prompts == []


def test_bool_int_float_choice_parsing():
    assert parse_value(FakeVariable("flag", "bool"), "yes") is True
    assert parse_value(FakeVariable("flag", "bool"), "N") is False
    assert parse_value(FakeVariable("port", "int"), "9000") == 9000
    assert parse_value(FakeVariable("ratio", "float"), "1.5") == 1.5
    license_var = FakeVariable("license", "choice", choices=("MIT", "Apache-2.0"))
    assert parse_value(license_var, "apache-2.0") == "Apache-2.0"
    assert parse_value(license_var, "2") == "Apache-2.0"
    with pytest.raises(ValueError):
        parse_value(FakeVariable("flag", "bool"), "maybe")
    with pytest.raises(ValueError):
        parse_value(FakeVariable("port", "int"), "eighty")
    with pytest.raises(ValueError):
        parse_value(license_var, "BSD")


def test_invalid_answer_reprompts():
    var = FakeVariable("backend_port", "int", default=8000, prompt="Backend port",
                       minimum=1, maximum=65535)
    input_fn, prompts, output = scripted(["not-a-port", "99999", "9000"])
    result = prompt_for_variables([var], {}, input_fn, output.append)
    assert result == {"backend_port": 9000}
    assert len(prompts) == 3
    assert any("Invalid value" in line for line in output)


def test_required_empty_reprompts_optional_empty_omitted():
    required = FakeVariable("author", required=True, prompt="Author")
    optional = FakeVariable("description", prompt="Description")
    input_fn, _prompts, output = scripted(["", "Mulchand", ""])
    result = prompt_for_variables([required, optional], {}, input_fn, output.append)
    assert result == {"author": "Mulchand"}
    assert any("required" in line for line in output)


def test_pattern_and_bounds_without_validate_method():
    slug = FakeVariable("slug", pattern=r"[a-z][a-z0-9-]*")
    with pytest.raises(ValueError):
        parse_value(slug, "Not A Slug")
    port = FakeVariable("port", "int", minimum=1, maximum=65535)
    with pytest.raises(ValueError):
        parse_value(port, "0")


def test_variable_validate_method_is_used():
    @dataclass
    class ShoutVariable(FakeVariable):
        def validate(self, value):
            if value == "bad":
                raise ValueError("bad is not allowed")
            return str(value).upper()

    var = ShoutVariable("word", prompt="Word")
    input_fn, _prompts, output = scripted(["bad", "hello"])
    result = prompt_for_variables([var], {}, input_fn, output.append)
    assert result == {"word": "HELLO"}


def test_secret_uses_injected_input_and_hides_default():
    var = FakeVariable("api_key", default="s3cret", prompt="API key", secret=True)
    input_fn, prompts, output = scripted(["hunter2"])
    result = prompt_for_variables([var], {}, input_fn, output.append)
    assert result == {"api_key": "hunter2"}
    assert "s3cret" not in prompts[0]


def test_eof_propagates():
    var = FakeVariable("author", prompt="Author")

    def raising_input(prompt: str = "") -> str:
        raise EOFError

    with pytest.raises(EOFError):
        prompt_for_variables([var], {}, raising_input, lambda _line: None)


def test_prompt_text_confirm_choice():
    input_fn, _p, output = scripted(["", "my-app"])
    assert prompt_text("Name", input_fn=input_fn, output_fn=output.append,
                       required=True) == "my-app"
    input_fn, _p, output = scripted(["maybe", "y"])
    assert prompt_confirm("Git?", input_fn=input_fn, output_fn=output.append) is True
    input_fn, _p, output = scripted([""])
    assert prompt_confirm("Git?", True, input_fn=input_fn,
                          output_fn=output.append) is True
    input_fn, _p, output = scripted(["2"])
    assert prompt_choice("Preset", ["mern", "fastapi-api"],
                         input_fn=input_fn, output_fn=output.append) == "fastapi-api"
    input_fn, _p, output = scripted(["nope", "mern"])
    assert prompt_choice("Preset", ["mern", "fastapi-api"],
                         input_fn=input_fn, output_fn=output.append) == "mern"
