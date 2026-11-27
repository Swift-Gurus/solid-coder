from dataclasses import dataclass

from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateLegacyFindingsVerifying,
)

"""
solid-name: LegacyGateVerificationRoles
solid-category: model
solid-description: Carries independent legacy identity-verification capabilities.
"""


@dataclass(frozen=True)
class LegacyGateVerificationRoles:
    typed_unit: LiveGateLegacyFindingsVerifying
    missing_unit: LiveGateLegacyFindingsVerifying
    scored_severity: LiveGateLegacyFindingsVerifying
