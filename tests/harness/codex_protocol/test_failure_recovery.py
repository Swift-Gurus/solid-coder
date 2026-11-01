"""Checks offline Codex failure recovery contracts."""

from testSupport.harness.codex_protocol.evidence import CodexProtocolEvidence
from testSupport.harness.codex_protocol.fixture import CodexProtocolFixture

"""
solid-name: TestCodexFailureRecovery
solid-category: unit-test
solid-description: Verifies offline Codex failure recovery requirements using preserved transcript and session evidence.
"""


class TestCodexFailureRecovery(CodexProtocolFixture):
    __test__ = True

    def test_recovered_script_error_remains_in_saved_evidence(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("start", '{"content":[{"type":"text","text":"ready"}]}'),
            self._call(
                "broken",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}}));",
            ),
            self._output(
                "broken",
                "Script failed\nScript error:\nSyntaxError: Unexpected token ')'",
            ),
            self._call(
                "retry",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}});",
            ),
            self._output("retry", '{"content":[{"type":"text","text":"done"}]}'),
        )

        self.sut.verify(self.run)
        evidence = CodexProtocolEvidence.model_validate_json(
            (self.root / "codex-protocol-evidence.json").read_text()
        )

        self.assertEqual(evidence.flow_next_attempts, 2)
        self.assertEqual(evidence.successful_flow_next_call_ids, ["retry"])
        self.assertEqual([event.call_id for event in evidence.failed_calls], ["broken"])
        self.assertIn("SyntaxError", evidence.failed_calls[0].texts[0])

    def test_recovered_error_with_unwrapped_responses_preserves_completed_server_evidence(
        self,
    ) -> None:
        self._write_transcript(
            self._call(
                "start",
                "const r = await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'}); text(r.content[0].text);",
            ),
            self._output("start", "Classify the supplied unit.", as_blocks=True),
            self._call(
                "broken",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}}));",
            ),
            self._output(
                "broken",
                "Script failed\nScript error:\nSyntaxError: Unexpected token ')'",
            ),
            self._call(
                "retry",
                "const r = await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}}); text(r.content[0].text);",
            ),
            self._output("retry", "Flow complete.", as_blocks=True),
        )
        self.run.run_directory.mkdir()
        (self.run.run_directory / "events.jsonl").write_text(
            '{"event":"run_started"}\n{"event":"session_step_recorded","session_id":"child"}\n{"event":"run_completed"}'
        )

        self.sut.verify(self.run)

        evidence = CodexProtocolEvidence.model_validate_json(
            (self.root / "codex-protocol-evidence.json").read_text()
        )
        self.assertEqual([event.call_id for event in evidence.failed_calls], ["broken"])
        self.assertIn("SyntaxError", evidence.failed_calls[0].texts[0])
