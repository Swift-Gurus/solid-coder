"""Defines one executable workflow step."""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.collection.collection_metric_calculation import CollectionMetricCalculation
from harness.condition.condition_declaration import ConditionDeclaration
from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.iteration.for_each_declaration import ForEachDeclaration
from harness.metric.metric_declaration import MetricDeclaration
from harness.output.output_spec import OutputSpec
from harness.rule.rule_assessment_declaration import RuleAssessmentDeclaration
from harness.step.operation_step import OperationStep
from harness.step.step_presentation_declaration import StepPresentationDeclaration

"""
solid-name: StepDef
solid-category: model
solid-spec: [SPEC-030, SPEC-027, SPEC-028, SPEC-037, SPEC-039]
solid-description: Represents a validated workflow step with its execution, dependency, and output contracts.
"""


@dataclass(frozen=True)
class StepDef:
    id: str
    prompt: str
    authored_prompt: str = ""
    presentation: StepPresentationDeclaration | None = None
    depends_on: list[str] = field(default_factory=list)
    outputs: list[OutputSpec] = field(default_factory=list)
    for_each: ForEachDeclaration | None = None
    condition: ConditionDeclaration | None = None
    type: str = "agent"
    mode: str | None = None
    prompt_file: str | None = None
    command: list[str] | str | None = None
    script_file: str | None = None
    executor: str | None = None
    args: list[str] | None = None
    timeout_seconds: int | None = None
    max_attempts: int = 3
    workflow_instance: IncludedWorkflowInstance | None = None
    metric: MetricDeclaration | None = None
    metric_calculation: CollectionMetricCalculation | None = None
    assessment: RuleAssessmentDeclaration | None = None
    operation: OperationStep | None = None

    @property
    def presentation_context(self) -> str | None:
        return self.presentation.context if self.presentation is not None else None
