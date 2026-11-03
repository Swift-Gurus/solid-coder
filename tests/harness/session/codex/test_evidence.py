"""Verifies isolated session component behavior offline."""

from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: TestCodexSessionEvidence
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies normalized timing and cumulative token evidence for captured sessions.
"""


class TestCodexSessionEvidence(CodexSessionFixture):
    def test_persists_normalized_execution_evidence(self) -> None:
        evidence = self.output.run(
            '{"type":"thread.started","thread_id":"codex-child"}\n',
            "completed",
            read_evidence=True,
        )
        self.assertEqual(evidence.elapsed_seconds, 12.5)
        self.assertTrue(evidence.token_usage.available)
        self.assertEqual(evidence.token_usage.input_tokens, 10)
        self.assertEqual(evidence.token_usage.cached_input_tokens, 4)
        self.assertEqual(evidence.token_usage.output_tokens, 2)
        self.assertEqual(evidence.token_usage.reasoning_output_tokens, 1)
        self.assertEqual(evidence.token_usage.total_tokens, 12)
