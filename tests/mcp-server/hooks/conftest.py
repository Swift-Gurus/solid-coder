"""
solid-description: Shared pytest configuration that makes hook modules importable across all hook test files without per-file path setup.
solid-category: unit-test
"""

import importlib.util
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_PRODUCTION_HOOKS = _HERE.parents[2] / "mcp-server" / "hooks"
_spec = importlib.util.spec_from_file_location(
    "_path_bootstrap", _HERE / "_path_bootstrap.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
_mod.ensure_on_path(_PRODUCTION_HOOKS, _HERE)


@pytest.fixture(autouse=True)
def _authenticated_claude_backend(monkeypatch):
    """Keep gate tests independent of the developer's shell credentials.

    Tests that cover the missing-key path clear the environment explicitly.
    """
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
