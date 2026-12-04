"""Verifies the release smoke checks use the intended Python environment."""

from pathlib import Path

import pytest

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmokeEnvironment
solid-category: unit-test
solid-description: Verifies that the release smoke checks exclude development-only Python dependencies.
"""


class TestReleaseSmokeEnvironment:
    def test_clean_environment_does_not_inherit_development_python(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("VIRTUAL_ENV", "/developer/.venv")
        monkeypatch.setenv("PYTHONPATH", "/developer/site-packages")
        monkeypatch.setenv("PATH", "/developer/.venv/bin")

        environment = SMOKE.clean_environment(
            tmp_path / "home",
            tmp_path / "host-bin",
            tmp_path / "plugin",
            tmp_path / "project",
        )

        assert "VIRTUAL_ENV" not in environment
        assert "PYTHONPATH" not in environment
        assert environment["PATH"] == f"{tmp_path / 'host-bin'}:/usr/bin:/bin"
