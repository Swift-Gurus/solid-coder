"""Isolates offline delegation test processes from ambient worker state."""

import pytest


@pytest.fixture
def isolated_delegation_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))


@pytest.fixture
def isolated_linked_processes(isolated_delegation_home, monkeypatch):
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
