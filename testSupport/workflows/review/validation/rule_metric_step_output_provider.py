"""Answers rule steps from a scenario's metric and exception expectations."""

from testSupport.workflows.review.validation.rule_step_output_providing import (
    RuleStepOutputProviding,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

"""
solid-name: RuleMetricStepOutputProvider
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Produces fake metric and exception replies with audit reasoning and evidence from the expectations of one rule validation scenario.
"""


class RuleMetricStepOutputProvider(RuleStepOutputProviding):
    def __init__(self, scenario: RuleValidationScenario) -> None:
        self._scenario = scenario

    def output_for(self, step_id: str, is_exception: bool) -> dict[str, object]:
        additional_info = {
            "reasoning": f"Measured {step_id} from the supplied source.",
            "evidence": f"Canonical {self._scenario.workflow_id} fixture evidence.",
        }
        if step_id == "classify_exception":
            return {
                "is_exception": is_exception,
                "additional_info": additional_info,
            }
        metric = next(
            expectation
            for expectation in self._scenario.metrics
            if expectation.step_id == step_id
        )
        return {
            "value": metric.value,
            "additional_info": additional_info,
        }
