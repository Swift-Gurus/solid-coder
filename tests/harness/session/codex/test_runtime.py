"""Verifies isolated session component behavior offline."""

import tempfile
from pathlib import Path

from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: TestCodexSessionRuntime
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies runtime diagnostics are preserved without authentication.
"""


class TestCodexSessionRuntime(CodexSessionFixture):
    def test_preserves_startup_diagnostics_without_copying_credentials(self) -> None:
        with tempfile.TemporaryDirectory() as artifacts:
            artifact_directory = Path(artifacts)
            with tempfile.TemporaryDirectory() as directory:
                codex_home = Path(directory)
                (codex_home / "log").mkdir()
                (codex_home / "log" / "codex-tui.log").write_text("MCP startup failed")
                (codex_home / "config.toml").write_text("plugins = true")
                (codex_home / "logs_1.sqlite").write_bytes(b"database")
                (codex_home / "logs_1.sqlite-wal").write_bytes(b"pending logs")
                (codex_home / "state_5.sqlite").write_bytes(b"state")
                (codex_home / "auth.json").write_text("do not preserve credentials")

                self.runtime.preserve(codex_home, artifact_directory)

            runtime = artifact_directory / "codex-runtime"
            self.assertEqual(
                sorted(
                    str(path.relative_to(runtime))
                    for path in runtime.rglob("*")
                    if path.is_file()
                ),
                [
                    "config.toml",
                    "log/codex-tui.log",
                    "logs_1.sqlite",
                    "logs_1.sqlite-wal",
                    "state_5.sqlite",
                ],
            )
            self.assertEqual(
                (runtime / "log" / "codex-tui.log").read_text(), "MCP startup failed"
            )
            self.assertEqual(
                (runtime / "logs_1.sqlite-wal").read_bytes(), b"pending logs"
            )
