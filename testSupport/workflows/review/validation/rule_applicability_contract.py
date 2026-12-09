"""Defines the applicability contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleApplicabilityContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that a rule workflow declares the scope, file extensions, unit kinds, and tags its scenario expects.
"""


class RuleApplicabilityContract(RuleValidationFlowCase):
    def test_declares_expected_rule_applicability(self) -> None:
        self.harness.applicability.assert_declared(
            self.harness.workflows.load(self.SCENARIO.workflow_id)
        )
