"""Checks offline Codex invocation failures contracts."""

from testSupport.harness.codex_protocol.fixture import CodexProtocolFixture

"""
solid-name: TestCodexInvocationFailures
solid-category: unit-test
solid-description: Verifies offline Codex invocation failures requirements using preserved transcript and session evidence.
"""


class TestCodexInvocationFailures(CodexProtocolFixture):
    __test__ = True

    def test_failed_start_is_not_a_successful_invocation(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output(
                "start", "Script failed\nTypeError: flow_start is not a function"
            ),
        )

        with self.assertRaisesRegex(AssertionError, "successful flow_start"):
            self.sut.verify(self.run)

        self.assertIn(
            "not a function", (self.root / "codex-protocol-evidence.json").read_text()
        )

    def test_mcp_error_response_cannot_satisfy_successful_start(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output(
                "start",
                '{"content":[{"type":"text","text":"unknown flow"}],"isError":true}',
            ),
        )

        with self.assertRaisesRegex(AssertionError, "successful flow_start"):
            self.sut.verify(self.run)

    def test_response_for_another_call_cannot_satisfy_start(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("unrelated", '{"content":[{"type":"text","text":"ready"}]}'),
        )

        with self.assertRaisesRegex(AssertionError, "successful flow_start"):
            self.sut.verify(self.run)
