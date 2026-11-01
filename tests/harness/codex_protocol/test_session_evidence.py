"""Checks offline Codex session evidence contracts."""

import json

from testSupport.harness.codex_protocol.fixture import CodexProtocolFixture
from testSupport.harness.live_review.assertions.assertions import LiveReviewAssertions
from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation

"""
solid-name: TestCodexSessionEvidence
solid-category: unit-test
solid-description: Verifies offline Codex session evidence requirements using preserved transcript and session evidence.
"""


class TestCodexSessionEvidence(CodexProtocolFixture):
    __test__ = True

    def test_unwrapped_responses_require_completed_server_evidence_for_the_same_session(
        self,
    ) -> None:
        self._write_transcript(
            self._call(
                "start",
                "const r = await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'}); text(r.content[0].text);",
            ),
            self._output("start", "Classify the supplied unit.", as_blocks=True),
            self._call(
                "next",
                "const r = await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}}); text(r.content[0].text);",
            ),
            self._output("next", "Flow complete.", as_blocks=True),
        )
        self.run.run_directory.mkdir()
        events = self.run.run_directory / "events.jsonl"
        for session in ["unrelated", "child"]:
            events.write_text(
                "\n".join(
                    [
                        '{"event":"run_started"}',
                        json.dumps(
                            {"event": "session_step_recorded", "session_id": session}
                        ),
                        '{"event":"run_completed"}',
                    ]
                )
            )
            if session == "unrelated":
                with self.assertRaisesRegex(AssertionError, "successful flow_start"):
                    self.sut.verify(self.run)
            else:
                self.sut.verify(self.run)

    def test_plain_completion_text_alone_does_not_prove_workflow_success(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("start", "Flow complete."),
            self._call(
                "next",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}});",
            ),
            self._output("next", "Flow complete."),
        )

        with self.assertRaisesRegex(AssertionError, "successful flow_start"):
            self.sut.verify(self.run)

    def test_workflow_failure_still_fails_after_successful_tool_calls(self) -> None:
        self._write_transcript(
            self._call(
                "start",
                "await tools.mcp__solid_coder_flow_engine__flow_start({flow:'srp'});",
            ),
            self._output("start", '{"content":[{"type":"text","text":"ready"}]}'),
            self._call(
                "next",
                "await tools.mcp__solid_coder_flow_engine__flow_next({outputs:{}});",
            ),
            self._output("next", '{"content":[{"type":"text","text":"failed"}]}'),
        )
        self.run.run_directory.mkdir()
        (self.run.run_directory / "events.jsonl").write_text('{"event":"run_failed"}\n')

        self.sut.verify(self.run)
        with self.assertRaisesRegex(AssertionError, "run_completed"):
            LiveReviewAssertions(self).verify(
                self.run.run_directory,
                LiveReviewExpectation(),
                self.fixture.read_text(),
            )

        self.assertTrue((self.root / "codex-protocol-evidence.json").is_file())
