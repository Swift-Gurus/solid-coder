"""Verifies isolated session component behavior offline."""

from testSupport.harness.review_comparison.review_comparison_stage_evidence import (
    ReviewComparisonStageEvidence,
)
from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: TestCodexSessionFailureHandling
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies failure diagnostics and unconditional isolated-session cleanup.
"""


class TestCodexSessionFailureHandling(CodexSessionFixture):
    def test_capture_failure_keeps_execution_failure_and_always_cleans_up(self) -> None:
        self.execute.side_effect = RuntimeError("execution failed")
        self.preserve.side_effect = OSError("capture failed")
        with self.assertRaisesRegex(RuntimeError, "execution failed") as raised:
            self.runner.run(self.request)
        self.assertIn("capture failed", " ".join(raised.exception.__cause__.__notes__))
        self.assertFalse(self.home.exists())

    def test_failed_execution_still_records_elapsed_time_and_unavailable_usage(
        self,
    ) -> None:
        self.execute.side_effect = RuntimeError("execution failed")
        with self.assertRaisesRegex(RuntimeError, "execution failed"):
            self.runner.run(self.request)
        evidence = ReviewComparisonStageEvidence.model_validate_json(
            (self.artifacts / "full-run-evidence.json").read_text()
        )
        self.assertEqual(evidence.elapsed_seconds, 12.5)
        self.assertFalse(evidence.token_usage.available)
        self.assertFalse(self.home.exists())
