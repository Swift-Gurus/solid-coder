"""Verifies isolated child-session protocol behavior."""

import os
from unittest.mock import patch

from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: TestCodexLiveSessionRunner
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies child-session identity, final output and isolated execution context.
"""


class TestCodexLiveSessionRunner(CodexSessionFixture):
    def test_workflow_child_replaces_inherited_legacy_session_type(self) -> None:
        with patch.dict(os.environ, {"SOLID_CODER_SESSION_TYPE": "health_check"}):
            self.output.run(
                '{"type":"thread.started","thread_id":"workflow-child"}\n', "completed"
            )
            environment = self.execute.call_args.args[1]
            self.assertEqual(environment["SOLID_CODER_SESSION_TYPE"], "workflow")
            self.assertEqual(os.environ.get("SOLID_CODER_SESSION_TYPE"), "health_check")

    def test_returns_child_thread_id_and_final_output(self) -> None:
        result = self.output.run(
            '{"type":"thread.started","thread_id":"codex-child"}\n', "completed"
        )
        self.assertEqual(result.session_id, "codex-child")
        self.assertEqual(result.final_output, "completed")

    def test_rejects_event_stream_without_child_thread_id(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "no child thread ID"):
            self.output.run('{"type":"turn.started"}\n', "completed")
