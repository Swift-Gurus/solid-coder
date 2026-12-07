"""Builds throwaway projects and runs the apple-build CLI against them."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

CLI_PATH = (
    Path(__file__).resolve().parents[4] / "mcp-server/build/apple/apple_build_cli.py"
)


class AppleBuildCliFixture:
    def __init__(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name).resolve()
        self._bin = self.root / "fake-bin"
        self.argv_log = self.root / "tuist-argv.log"
        self.project = self.root / "project"
        self.project.mkdir()

    def close(self) -> None:
        self._directory.cleanup()

    def with_package_swift(self) -> "AppleBuildCliFixture":
        (self.project / "Package.swift").write_text("// fake")
        return self

    def with_xcodeproj(self) -> "AppleBuildCliFixture":
        (self.project / "App.xcodeproj").mkdir()
        return self

    def with_tuist(self) -> "AppleBuildCliFixture":
        (self.project / "Tuist.swift").write_text("// fake")
        return self

    def tuist_calls(self) -> list[str]:
        if not self.argv_log.exists():
            return []
        return self.argv_log.read_text().splitlines()

    def run(
        self, *arguments: str, tuist_test_exit: int = 0
    ) -> subprocess.CompletedProcess:
        self._install_fake_tuist()
        environment = {
            **os.environ,
            "PATH": f"{self._bin}{os.pathsep}{os.environ['PATH']}",
            "FAKE_TUIST_LOG": str(self.argv_log),
            "FAKE_TUIST_TEST_EXIT": str(tuist_test_exit),
        }
        return subprocess.run(
            [sys.executable, str(CLI_PATH), *arguments],
            check=False,
            cwd=self.project,
            env=environment,
            capture_output=True,
            text=True,
            timeout=120,
        )

    def _install_fake_tuist(self) -> None:
        self._bin.mkdir(exist_ok=True)
        script = self._bin / "tuist"
        script.write_text(
            '#!/bin/sh\necho "$@" >> "$FAKE_TUIST_LOG"\n'
            '[ "$1" = test ] && exit "$FAKE_TUIST_TEST_EXIT"\nexit 0\n'
        )
        script.chmod(0o755)
