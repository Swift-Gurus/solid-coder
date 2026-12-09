"""Defines the canonical instruction contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleInstructionContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that a rule workflow presents the canonical detection and exception instructions of its principle.
"""


class RuleInstructionContract(RuleValidationFlowCase):
    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        self.harness.prompts.assert_canonical_instructions(
            self.harness.runner.complete()
        )
