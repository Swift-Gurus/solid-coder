from unittest import TestCase

from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateRuleCoverageVerifying,
)

"""
solid-name: LiveGateRuleCoverageVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies observed rule families match the required source or fixture coverage.
"""


class LiveGateRuleCoverageVerification(LiveGateRuleCoverageVerifying):
    def __init__(self, assertions: TestCase) -> None:
        self._assertions = assertions

    def verify(self, observed: set[str], required: set[str]) -> None:
        self._assertions.assertEqual(observed, required)
