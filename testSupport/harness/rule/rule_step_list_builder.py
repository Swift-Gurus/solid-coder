"""Builds executable rule step lists for exception declaration tests."""

from harness.step.step_def import StepDef

"""
solid-name: RuleStepListBuilder
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Builds an ordered list of executable rule steps mixing metric and exception-typed steps for exception source derivation tests.
"""


class RuleStepListBuilder:
    def __init__(self) -> None:
        self._steps: list[StepDef] = []

    def with_metric_step(self, step_id: str) -> "RuleStepListBuilder":
        self._steps.append(StepDef(id=step_id, prompt="", type="metric"))
        return self

    def with_exception_step(self, step_id: str) -> "RuleStepListBuilder":
        self._steps.append(StepDef(id=step_id, prompt="", type="exception"))
        return self

    def build(self) -> list[StepDef]:
        return list(self._steps)
