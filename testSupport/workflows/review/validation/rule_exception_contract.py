"""Defines the exception handling contract of executable review-rule workflows."""

from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleExceptionContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that an excepted rule scores every metric as compliant while keeping the audit evidence.
"""


class RuleExceptionContract(RuleValidationFlowCase):
    def test_exception_makes_metric_decisions_compliant_without_hiding_evidence(
        self,
    ) -> None:
        checkpoint = self.harness.runner.complete(is_exception=True)

        self.harness.scoring.assert_excepted_decisions_compliant(
            checkpoint, self.harness.results.rule_result(checkpoint.run_id)
        )
