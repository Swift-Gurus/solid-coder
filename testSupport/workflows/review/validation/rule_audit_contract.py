"""Defines the metric audit contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleAuditContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that metric measurements without audit information are rejected and that scored metrics carry derivation and evidence.
"""


class RuleAuditContract(RuleValidationFlowCase):
    def test_metric_measurements_are_audited_before_scoring(self) -> None:
        self.harness.audit.assert_audited_before_scoring()
