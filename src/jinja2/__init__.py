# Minimal stub implementation of a subset of Jinja2 features used in tests.
# This is NOT a full Jinja2 implementation. It only supports a very small
# subset of syntax required by the unit tests bundled with this repository.

import os
import json
import re

__all__ = [
    "Environment",
    "FileSystemLoader",
    "TemplateNotFound",
    "TemplateError",
    "select_autoescape",
]

class TemplateNotFound(Exception):
    """Exception raised when a template cannot be located."""

class TemplateError(Exception):
    """Generic template error used for compatibility."""

class FileSystemLoader:
    """Simple loader that reads templates from a filesystem path."""

    def __init__(self, searchpath):
        self.searchpath = searchpath

    def load(self, name):
        path = os.path.join(self.searchpath, name)
        if not os.path.exists(path):
            raise TemplateNotFound(name)
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

class Environment:
    """Simplified template environment."""

    def __init__(self, loader):
        self.loader = loader
        # Provide a ``globals`` attribute similar to the real Jinja2
        # implementation so tests can register helper functions.
        self.globals = {}

    def get_template(self, name):
        source = self.loader.load(name)
        return Template(source, self)

def select_autoescape(_):
    """Return a callable used to determine autoescaping.

    This stubbed version never escapes templates since the unit tests don't
    rely on the real Jinja2 autoescaping behaviour.
    """
    return lambda filename: False

class Template:
    """Represents a compiled template."""

    def __init__(self, source, env):
        self.env = env
        self._render = compile_template(source)

    def render(self, *args, **kwargs):
        if args:
            context = args[0]
        else:
            context = kwargs
        # Merge environment globals with the provided context. This mirrors the
        # behaviour of the real Jinja2 ``Environment`` where ``env.globals`` are
        # always available to templates.
        full_context = {**self.env.globals, **context}
        # Inject context variables into the template's global namespace so that
        # stubbed control flow statements like ``if`` and ``for`` can access
        # them.  This mimics the behaviour of real Jinja2 templates where
        # context variables are available directly in the template scope.
        self._render.__globals__.update(full_context)
        return self._render(full_context)

TOKEN_RE = re.compile(r"({{.*?}}|{%.*?%})", re.DOTALL)

def _handle_expr(expr):
    expr = expr.strip()
    if "| tojson" in expr:
        expr = expr.replace("| tojson", "")
        expr = f"json.dumps({expr})"
    if "| lower" in expr:
        expr = expr.replace("| lower", "")
        expr = f"str({expr}).lower()"
    if "| default(" in expr:
        default_value = expr.split("| default(", 1)[1].rsplit(")", 1)[0]
        expr = expr.split("|", 1)[0].strip()
        expr = f"({expr} if {expr} else {default_value})"
    return expr

def compile_template(source):
    """Compile a template string into a render function."""
    code_lines = ["def _render(context):", "    result = []", "    _append = result.append"]
    indent = 0
    pos = 0
    for match in TOKEN_RE.finditer(source):
        text = source[pos:match.start()]
        if text:
            code_lines.append("    " + "    " * indent + f"_append({text!r})")
        token = match.group(0)
        if token.startswith("{{"):
            expr = _handle_expr(token[2:-2])
            # Inject the expression directly into the generated function so that
            # loop variables and any values from ``env.globals`` are resolved
            # using normal Python name lookup rules.
            code_lines.append(
                "    " + "    " * indent + f"_append(str({expr}))"
            )
        else:
            stmt = token[2:-2].strip()
            if stmt.startswith("for ") or stmt.startswith("if "):
                code_lines.append("    " + "    " * indent + stmt + ":")
                indent += 1
            elif stmt.startswith("elif "):
                code_lines.append("    " + "    " * (indent - 1) + stmt + ":")
            elif stmt == "else":
                code_lines.append("    " + "    " * (indent - 1) + "else:")
            elif stmt.startswith("endfor") or stmt.startswith("endif"):
                indent -= 1
            else:
                # unsupported statement: ignore
                pass
        pos = match.end()
    tail = source[pos:]
    if tail:
        code_lines.append("    " + "    " * indent + f"_append({tail!r})")

    code_lines.append("    return ''.join(result)")
    namespace = {"json": json}
    code = "\n".join(code_lines)
    exec(code, namespace)
    return namespace["_render"]
