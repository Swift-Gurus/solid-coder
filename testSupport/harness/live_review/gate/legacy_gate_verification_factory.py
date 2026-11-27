import tempfile
from pathlib import Path
from unittest import TestCase

from findings.review_severity import ReviewSeverity
from findings.review_violation import ReviewViolation
from llm_config import LlmConfig

from testSupport.harness.codex_protocol.reader_factory import (
    CodexTranscriptReaderFactory,
)
from testSupport.harness.live_review.gate.gate_fixture_context_factory import (
    GateFixtureContextFactory,
)
from testSupport.harness.live_review.gate.legacy_gate_findings_writer import (
    LegacyGateFindingsWriter,
)
from testSupport.harness.live_review.gate.legacy_gate_verification_roles import (
    LegacyGateVerificationRoles,
)
from testSupport.harness.live_review.gate.legacy_missing_unit_verification import (
    LegacyMissingUnitVerification,
)
from testSupport.harness.live_review.gate.legacy_scored_severity_verification import (
    LegacyScoredSeverityVerification,
)
from testSupport.harness.live_review.gate.live_gate_findings_verification_factory import (
    LiveGateFindingsVerificationFactory,
)
from testSupport.harness.live_review.gate.live_gate_preparation_factory import (
    LiveGatePreparationFactory,
)
from testSupport.harness.live_review.gate.live_gate_rule_coverage_verification import (
    LiveGateRuleCoverageVerification,
)

"""
solid-name: LegacyGateVerificationFactory
solid-category: unit-test
solid-description: Creates isolated legacy identity-verification scenarios.
"""


class LegacyGateVerificationFactory:
    def make(
        self, assertions: TestCase, repository: Path
    ) -> LegacyGateVerificationRoles:
        temporary = tempfile.TemporaryDirectory()
        assertions.addCleanup(temporary.cleanup)
        case = GateFixtureContextFactory(repository).make(assertions, "legacy")
        LiveGatePreparationFactory().make(case).prepare()
        case.audit = Path(temporary.name) / "audit"
        case.llm = LlmConfig(backend="llama")
        writer = LegacyGateFindingsWriter()
        writer.write(case)
        verifier = LiveGateFindingsVerificationFactory().make(
            case,
            CodexTranscriptReaderFactory().make_health_reader().read,
            LiveGateRuleCoverageVerification(assertions),
        )
        return LegacyGateVerificationRoles(
            typed_unit=verifier,
            missing_unit=LegacyMissingUnitVerification(case, verifier, assertions),
            scored_severity=LegacyScoredSeverityVerification(
                case,
                verifier,
                writer,
                {"srp": (ReviewViolation("SRP-1", ReviewSeverity.SEVERE),)},
            ),
        )
