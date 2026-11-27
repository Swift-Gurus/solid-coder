import unittest
from pathlib import Path

from testSupport.harness.live_review.gate.legacy_gate_verification_factory import (
    LegacyGateVerificationFactory,
)
from testSupport.harness.live_review.gate.legacy_gate_verification_roles import (
    LegacyGateVerificationRoles,
)

"""
solid-name: TestLegacyGateFindingsVerification
solid-category: unit-test
solid-description: Coordinates legacy typed-unit identity and missing-unit verification scenarios.
"""


class TestLegacyGateFindingsVerification(unittest.TestCase):
    _verification: LegacyGateVerificationRoles

    def setUp(self) -> None:
        self._verification = LegacyGateVerificationFactory().make(
            self, Path(__file__).resolve().parents[4]
        )

    def test_wire_unit_names_are_verified_through_the_typed_batch_parser(self) -> None:
        self._verification.typed_unit.verify_legacy()

    def test_missing_expected_unit_is_rejected(self) -> None:
        self._verification.missing_unit.verify_legacy()

    def test_persisted_severe_findings_require_denial(self) -> None:
        self._verification.scored_severity.verify_legacy()
