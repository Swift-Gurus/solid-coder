from collections.abc import Callable
from functools import partial
from pathlib import Path
from unittest import TestCase

from diagnostics.stderr_logger import StderrLogger
from findings.mcp_batch_submission_builder import McpBatchSubmissionBuilder
from harness.collection.strict_collection_value_matcher import (
    StrictCollectionValueMatcher,
)
from harness.rule.rule_applicability_evaluator import RuleApplicabilityEvaluator
from harness.rule.rule_selection_evaluator import RuleSelectionEvaluator
from harness.rule.rule_values_matcher import RuleValuesMatcher
from harness.rule.rule_values_renderer import RuleValuesRenderer
from harness.validation.strict_value_comparator import StrictValueComparator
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
from testSupport.harness.live_review.gate.live_gate_legacy_findings_verification import (
    LiveGateLegacyFindingsVerification,
)
from testSupport.harness.live_review.gate.live_gate_result_verification import (
    LiveGateResultVerification,
)
from testSupport.harness.live_review.gate.live_gate_rule_coverage_verification import (
    LiveGateRuleCoverageVerification,
)
from testSupport.harness.live_review.gate.live_gate_workflow_eligibility import (
    LiveGateWorkflowEligibility,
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
        coverage: LiveGateRuleCoverageVerification,
    ) -> LiveGateFindingsVerifying:
        applicability = RuleApplicabilityEvaluator(
            RuleSelectionEvaluator(
                RuleValuesMatcher(
                    StrictCollectionValueMatcher(StrictValueComparator())
                ),
                RuleValuesRenderer(TypeAdapter(list[str])),
            )
        )
        eligibility = LiveGateWorkflowEligibility(applicability)
        return LiveGateResultVerification(
            workflow=LiveGateWorkflowFindingsVerification(
                case,
                partial(coverage.verify_workflow, project=eligibility.project),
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
