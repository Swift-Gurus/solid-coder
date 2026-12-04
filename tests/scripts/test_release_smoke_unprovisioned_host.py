"""Verifies the release smoke checks use the intended Python environment."""

import subprocess
import sys
from pathlib import Path

import pytest

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmokeUnprovisionedHost
solid-category: unit-test
solid-description: Verifies that the release smoke checks exclude development-only Python dependencies.
"""


class TestReleaseSmokeUnprovisionedHost:
    def test_unprovisioned_desktop_python_fails_without_development_dependencies(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        package = tmp_path / "installed package"
        SMOKE.copy_package((Path(__file__).resolve().parents[2]), package)
        host = tmp_path / "unprovisioned-host"
        subprocess.run(
            [sys._base_executable, "-I", "-m", "venv", "--without-pip", str(host)],
            check=True,
        )
        monkeypatch.setenv("PYTHONPATH", "/developer/.venv/site-packages")

        failures = SMOKE.smoke(package, host / "bin/python3.12")

        assert failures
        assert "claude/docs" in failures[0]
        assert "No module named 'pydantic'" in failures[0]
