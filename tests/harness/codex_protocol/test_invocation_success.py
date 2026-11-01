"""Checks offline Codex invocation success contracts."""

from testSupport.harness.codex_protocol.evidence import CodexProtocolEvidence
from testSupport.harness.codex_protocol.fixture import CodexProtocolFixture

"""
solid-name: TestCodexInvocationSuccess
solid-category: unit-test
solid-description: Verifies offline Codex invocation success requirements using preserved transcript and session evidence.
"""


class TestCodexInvocationSuccess(CodexProtocolFixture):
    __test__ = True

    def test_discovery_before_successful_workflow_calls_is_recorded_not_rejected(
        self,
    ) -> None:
        self._write_transcript(
            self._call(
                "discover", "text(ALL_TOOLS.filter(t => t.name.includes('flow')));"
            ),
            self._output(
                "discover", "Registered flow_start and flow_next", as_blocks=True
            ),
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output(
                "start", '{"content":[{"type":"text","text":"ready"}]}', as_blocks=True
            ),
            self._call(
                "next",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}});",
            ),
            self._output("next", '{"content":[{"type":"text","text":"done"}]}'),
        )

        self.sut.verify(self.run)
        evidence = CodexProtocolEvidence.model_validate_json(
            (self.root / "codex-protocol-evidence.json").read_text()
        )

        self.assertEqual(evidence.discovery_call_ids, ["discover"])
        self.assertEqual(evidence.discovery_output_characters, 35)
        self.assertEqual(evidence.startup.elapsed_seconds, 1)
        self.assertEqual(evidence.successful_flow_next_call_ids, ["next"])

    def test_startup_usage_is_separate_from_later_review_usage(self) -> None:
        self._write_transcript(
            '{"timestamp":"2026-10-02T00:00:00.5Z","type":"event_msg",'
            '"payload":{"type":"token_count","info":{"total_token_usage":'
            '{"input_tokens":100,"cached_input_tokens":50,"cache_write_input_tokens":0,'
            '"output_tokens":10,"reasoning_output_tokens":0,"total_tokens":110}}}}',
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("start", '{"content":[{"type":"text","text":"ready"}]}'),
            self._call(
                "next",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}});",
            ),
            self._output("next", '{"content":[{"type":"text","text":"done"}]}'),
            '{"timestamp":"2026-10-02T00:00:03Z","type":"event_msg",'
            '"payload":{"type":"token_count","info":{"total_token_usage":'
            '{"input_tokens":200,"cached_input_tokens":100,"cache_write_input_tokens":0,'
            '"output_tokens":20,"reasoning_output_tokens":0,"total_tokens":220}}}}',
        )

        self.sut.verify(self.run)
        evidence = CodexProtocolEvidence.model_validate_json(
            (self.root / "codex-protocol-evidence.json").read_text()
        )

        self.assertEqual(evidence.startup.token_usage.total_tokens, 110)
        self.assertNotIn(self.fixture.read_text(), evidence.model_dump_json())

    def test_missing_next_is_not_a_completed_protocol(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("start", '{"content":[{"type":"text","text":"ready"}]}'),
        )

        with self.assertRaisesRegex(AssertionError, "successful flow_next"):
            self.sut.verify(self.run)

    def test_missing_codex_transcript_fails_instead_of_skipping_validation(
        self,
    ) -> None:
        with self.assertRaisesRegex(AssertionError, "Codex transcript"):
            self.sut.verify(self.run)
