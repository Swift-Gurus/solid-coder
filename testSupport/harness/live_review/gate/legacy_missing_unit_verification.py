from unittest import TestCase

from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateLegacyFindingsVerifying,
)

"""
solid-name: LegacyMissingUnitVerification
solid-category: unit-test
solid-description: Verifies persisted legacy findings reject absent expected source units.
"""


class LegacyMissingUnitVerification(LiveGateLegacyFindingsVerifying):
    def __init__(
        self,
        case: LiveGateContext,
        verifier: LiveGateLegacyFindingsVerifying,
        assertions: TestCase,
    ) -> None:
        self._case = case
        self._verifier = verifier
        self._assertions = assertions

    def verify_legacy(self) -> None:
        self._case.EXPECTED_UNIT_NAMES = ["MissingUnit"]
        with self._assertions.assertRaises(AssertionError):
            self._verifier.verify_legacy()
