"""Builds rule workflow validation scopes for structure validation tests."""

from harness.metric.metric_declaration import MetricDeclaration
from harness.rule.rule_declaration import RuleDeclaration
from harness.rule.rule_exception_decision import RuleExceptionDecision
from harness.rule.rule_workflow_validation_scope import RuleWorkflowValidationScope
from harness.step.step_declaration import StepDeclaration

"""
solid-name: RuleWorkflowScopeBuilder
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Builds a granular rule workflow validation scope with a metric step and a chosen number of exception steps or a fixed exception.
"""


class RuleWorkflowScopeBuilder:
    def __init__(self) -> None:
        self._exception_steps = 0
        self._fixed: RuleExceptionDecision | None = None

    def with_exception_steps(self, count: int) -> "RuleWorkflowScopeBuilder":
        self._exception_steps = count
        return self

    def with_fixed_exception(
        self, decision: RuleExceptionDecision
    ) -> "RuleWorkflowScopeBuilder":
        self._fixed = decision
        return self

    def build(self) -> RuleWorkflowValidationScope:
        metric = MetricDeclaration.model_validate(
            {
                "metric_id": "TEST-1",
                "value": {"type": "integer"},
                "scoring": {"severe": {"operator": "greater_than", "value": 1}},
            }
        )
        return RuleWorkflowValidationScope(
            workflow_id="structure-test",
            declaration=RuleDeclaration(exception=self._fixed),
            steps=[
                StepDeclaration(id="measure", type="metric", metric=metric),
                *(
                    StepDeclaration(id=f"exception_{index}", type="exception")
                    for index in range(self._exception_steps)
                ),
            ],
        )
