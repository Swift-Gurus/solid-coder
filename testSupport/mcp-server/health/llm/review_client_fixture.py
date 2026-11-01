"""Installs offline review clients for process-boundary configuration tests."""

import os
import sys
from pathlib import Path

import pytest

"""
solid-name: review_clients
solid-category: unit-test
solid-description: Provides isolated command substitutes that report review session launch settings.
"""


@pytest.fixture
def review_clients(tmp_path, isolated_configuration_home, monkeypatch):
    directory = tmp_path / "bin"
    directory.mkdir()
    source = Path(__file__).parent / "fixtures/fixture-1/client.py"
    for name in ("claude", "codex"):
        executable = directory / name
        executable.write_text(
            f"#!{sys.executable}\n{source.read_text(encoding='utf-8')}",
            encoding="utf-8",
        )
        executable.chmod(0o755)
    monkeypatch.setenv("PATH", f"{directory}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("MAX_MCP_OUTPUT_TOKENS", "8192")
    monkeypatch.setenv("REVIEW_FIXTURE_INHERITED", "preserved")
    root = tmp_path / "project"
    root.mkdir()
    (root / ".git").mkdir()
    (root / ".solid-coder").mkdir()
    return root
