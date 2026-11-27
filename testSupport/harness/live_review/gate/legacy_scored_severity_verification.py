from findings.review_violation import ReviewViolation

from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext
from testSupport.harness.live_review.gate.live_gate_findings_contracts import (
    LegacyGateFindingsWriting,
)
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateLegacyFindingsVerifying,
)

"""
solid-name: LegacyScoredSeverityVerification
solid-category: unit-test
solid-description: Verifies persisted severe legacy findings require a denied write.
"""


class LegacyScoredSeverityVerification(LiveGateLegacyFindingsVerifying):
    def __init__(
        self,
        case: LiveGateContext,
        verifier: LiveGateLegacyFindingsVerifying,
        writer: LegacyGateFindingsWriting,
        violations: dict[str, tuple[ReviewViolation, ...]],
    ) -> None:
        self._case = case
        self._verifier = verifier
        self._writer = writer
        self._violations = violations

    def verify_legacy(self) -> None:
        self._case.EXPECTED_DECISION = "deny"
        self._writer.write(self._case, self._violations)
        self._verifier.verify_legacy()
