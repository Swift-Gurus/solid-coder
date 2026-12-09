"""Defines the step exposure contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RulePromptContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that a rule workflow exposes only its model-owned steps without echoing the reviewed source.
"""


class RulePromptContract(RuleValidationFlowCase):
    def test_exposes_only_model_owned_steps_and_one_exception(self) -> None:
        self.harness.prompts.assert_exposed_steps(
            self.harness.runner.complete(),
            self.harness.fixture.source,
            self.harness.fixture.name,
        )
