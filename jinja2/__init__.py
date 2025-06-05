"""Compatibility wrapper to expose the stub jinja2 implementation."""
from importlib import import_module

_stub = import_module("src.jinja2")

globals().update({k: getattr(_stub, k) for k in _stub.__all__})
