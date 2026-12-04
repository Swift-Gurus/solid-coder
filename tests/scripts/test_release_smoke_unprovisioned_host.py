"""Verifies the release smoke reports runtime provisioning failures."""

import subprocess
import sys
from pathlib import Path

import pytest

from testSupport.scripts.release_smoke_module import SMOKE

"""
solid-name: TestReleaseSmokeUnprovisionedHost
solid-category: unit-test
solid-description: Verifies that the release smoke reports a failure when the plugin cannot provision its own runtime on the host.
"""


class TestReleaseSmokeUnprovisionedHost:
    def test_unprovisioned_host_fails_when_the_runtime_cannot_be_installed(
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
        monkeypatch.setenv("PIP_NO_INDEX", "1")

        failures = SMOKE.smoke(package, host / "bin/python3.12")

        assert failures
        assert "claude/apple-build" in failures[0]
        assert "failed to install runtime" in failures[0]
