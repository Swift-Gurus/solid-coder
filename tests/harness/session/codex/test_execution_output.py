"""Verifies isolated session component behavior offline."""

import tempfile
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from testSupport.harness.session.codex.fixture import CodexSessionFixture
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)

"""
solid-name: TestCodexExecutionOutput
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies preservation of raw and partial session process diagnostics.
"""


class TestCodexExecutionOutput(CodexSessionFixture):
    def test_timeout_preserves_partial_bytes_and_original_failure(self) -> None:
        from subprocess import TimeoutExpired

        with tempfile.TemporaryDirectory() as directory:
            artifacts = Path(directory)
            failure = TimeoutExpired(
                ["codex"],
                10,
                output=b"partial events\n",
                stderr=b"partial diagnostic\n",
            )
            with (
                patch(
                    "testSupport.harness.session.codex_live_session_runner_factory.subprocess.run",
                    side_effect=failure,
                ),
                self.assertRaises(TimeoutExpired),
            ):
                CodexLiveSessionRunnerFactory().make_components().execution.execute(
                    self.request, {}, artifacts / "last-message.txt", artifacts
                )

            self.assertEqual(
                (artifacts / "codex-events.jsonl").read_text(), "partial events\n"
            )
            self.assertEqual(
                (artifacts / "codex-stderr.log").read_text(), "partial diagnostic\n"
            )

    def test_preserves_raw_command_output(self) -> None:
        completed = CompletedProcess(
            args=["codex"],
            returncode=0,
            stdout='{"type":"thread.started","thread_id":"codex-child"}\n',
            stderr="diagnostic",
        )
        with tempfile.TemporaryDirectory() as directory:
            artifact_directory = Path(directory)
            with patch(
                "testSupport.harness.session.codex_live_session_runner_factory.subprocess.run",
                return_value=completed,
            ):
                event_stream = (
                    CodexLiveSessionRunnerFactory()
                    .make_components()
                    .execution.execute(
                        self.request,
                        {},
                        artifact_directory / "last-message.txt",
                        artifact_directory,
                    )
                )

            self.assertEqual(event_stream, completed.stdout)
            self.assertEqual(
                (artifact_directory / "codex-events.jsonl").read_text(),
                completed.stdout,
            )
            self.assertEqual(
                (artifact_directory / "codex-stderr.log").read_text(),
                completed.stderr,
            )
