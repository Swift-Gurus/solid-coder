from collections.abc import Callable
from pathlib import Path
from unittest import TestCase

from diagnostics.stderr_logger import StderrLogger
from findings.mcp_batch_submission_builder import McpBatchSubmissionBuilder
from legacy_health_violation_payload import LegacyHealthViolationPayload
from pydantic import TypeAdapter
from typed_legacy_violation_extractor import TypedLegacyViolationExtractor
from violation_extractor import ViolationExtractor

from testSupport.harness.codex.transcript.codex_health_review_submission import (
    CodexHealthReviewSubmission,
)
from testSupport.harness.live_review.assertions.assertions import LiveReviewAssertions
from testSupport.harness.live_review.assertions.evidence_reader import (
    LiveReviewEvidenceReader,
)
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateFindingsVerifying,
)
from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateRuleCoverageVerifying,
)
from testSupport.harness.live_review.gate.live_gate_legacy_findings_verification import (
    LiveGateLegacyFindingsVerification,
)
from testSupport.harness.live_review.gate.live_gate_result_verification import (
    LiveGateResultVerification,
)
from testSupport.harness.live_review.gate.live_gate_workflow_evidence_builder import (
    LiveGateWorkflowEvidenceBuilder,
)
from testSupport.harness.live_review.gate.live_gate_workflow_findings_verification import (
    LiveGateWorkflowFindingsVerification,
)

"""
solid-name: LiveGateFindingsVerificationFactory
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Creates live gate findings verification capabilities.
"""


class LiveGateFindingsVerificationFactory:
    def make(
        self,
        case,
        read_submissions: Callable[[Path], list[CodexHealthReviewSubmission]],
        coverage: LiveGateRuleCoverageVerifying,
    ) -> LiveGateFindingsVerifying:
        return LiveGateResultVerification(
            workflow=LiveGateWorkflowFindingsVerification(
                case,
                coverage,
                LiveGateWorkflowEvidenceBuilder(LiveReviewEvidenceReader()),
                LiveReviewAssertions(TestCase()),
            ),
            legacy=LiveGateLegacyFindingsVerification(
                case,
                read_submissions,
                McpBatchSubmissionBuilder(),
                coverage,
                TypedLegacyViolationExtractor(
                    legacy=ViolationExtractor(logger=StderrLogger()),
                    adapter=TypeAdapter(list[LegacyHealthViolationPayload]),
                ),
            ),
        )
