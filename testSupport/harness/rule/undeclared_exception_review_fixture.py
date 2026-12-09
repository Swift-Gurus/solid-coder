"""Prepares review results of a rule that declares no exception."""

from findings.metric_additional_info import MetricAdditionalInfo
from harness.metric.unavailable_rule_metric import UnavailableRuleMetric
from harness.review.review_result import ReviewResult
from harness.rule.rule_review_provenance import RuleReviewProvenance
from harness.rule.rule_review_result import RuleReviewResult
from source.analysis.operations.source_introduction_evidence import (
    SourceIntroductionEvidence,
)
from source.source_unit_identity import SourceUnitIdentity

"""
solid-name: UndeclaredExceptionReviewFixture
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Arranges a health-gate review scenario where a rule declares no exception and reports an unverifiable metric, together with new-interface source comparison evidence.
"""


class UndeclaredExceptionReviewFixture:
    def __init__(self) -> None:
        self.source_unit = SourceUnitIdentity(
            source_identity="/project/Feature.swift", unit_identity="Reading"
        )

    def review(self) -> ReviewResult:
        rule = RuleReviewResult(
            workflow_id="isp",
            rule_instance_id="review-1",
            provenance=RuleReviewProvenance(
                kind="included",
                scope_identity="review-1",
                source_index=0,
                source_unit=self.source_unit,
            ),
            severity=None,
            metrics=[],
            unavailable_metrics=[
                UnavailableRuleMetric(
                    metric_id="ISP-3",
                    observation_id="value",
                    additional_info=MetricAdditionalInfo(
                        reasoning="Unverified.", evidence="Audit evidence."
                    ),
                )
            ],
        )
        return ReviewResult(workflow_id="review", severity=None, rule_results=[rule])

    def introductions(self, verified: bool) -> SourceIntroductionEvidence:
        return SourceIntroductionEvidence(
            verified_interfaces=[self.source_unit] if verified else [],
            reasoning="Original/proposed source comparison.",
            evidence="Original and proposed hashes.",
        )
