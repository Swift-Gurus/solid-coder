from collections.abc import Callable
from pathlib import Path

from harness.review.review_result import ReviewResult
from harness.rule.rule_review_result import RuleReviewResult
from health_violation_block_formatter import HealthViolationBlockFormatter
from scored_review_violation_selector import ScoredReviewViolationSelector

from testSupport.harness.live_review.gate.live_gate_findings_contracts import (
    LiveGateChecksVerifying,
    LiveGateWorkflowEvidenceBuilding,
)
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateWorkflowFindingsVerifying,
)

"""
solid-name: LiveGateWorkflowFindingsVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies persisted workflow findings against source outcomes, coverage and fixture checks.
"""


class LiveGateWorkflowFindingsVerification(LiveGateWorkflowFindingsVerifying):
    def __init__(
        self,
        case,
        verify_coverage: Callable[[Path | None, dict, ReviewResult], None],
        evidence: LiveGateWorkflowEvidenceBuilding,
        checks: LiveGateChecksVerifying,
    ) -> None:
        self._case = case
        self._verify_coverage = verify_coverage
        self._evidence = evidence
        self._checks = checks

    def verify(self, run_directory: Path, denial: str) -> None:
        case = self._case
        review_directory = run_directory / "results" / "review"
        result = ReviewResult.model_validate_json(
            (review_directory / "result.json").read_text()
        )
        expected_workflow = getattr(case, "REVIEW_WORKFLOW_ID", "solid-gate-on-write")
        case.assertions.assertEqual(result.workflow_id, expected_workflow)
        case.assertions.assertEqual(
            result.severity,
            "SEVERE" if case.EXPECTED_DECISION == "deny" else "COMPLIANT",
        )
        case.assertions.assertEqual(
            len({rule.rule_instance_id for rule in result.rule_results}),
            len(result.rule_results),
        )
        for rule in result.rule_results:
            persisted = (
                review_directory
                / rule.workflow_id
                / rule.rule_instance_id
                / "result.json"
            )
            case.assertions.assertEqual(
                RuleReviewResult.model_validate_json(persisted.read_text()), rule
            )
            case.assertions.assertEqual(rule.scoring_authority, "mcp")
        case.assertions.assertTrue(result.rule_results)
        if case.EXPECTED_DECISION == "allow":
            case.assertions.assertTrue(
                all(rule.severity == "COMPLIANT" for rule in result.rule_results)
            )
        if getattr(case, "PARALLEL_DELEGATE", None):
            blocking = ScoredReviewViolationSelector().select(result)
            denial = (
                HealthViolationBlockFormatter().format_block_reason(blocking)
                if blocking
                else ""
            )
        document = self._evidence.build(
            run_directory,
            case.content,
            denial,
            result,
        )
        self._verify_coverage(getattr(case, "PROJECT_ROOT", None), document, result)
        for expected in case._expectations:
            self._checks.verify_checks(document, expected.checks)
