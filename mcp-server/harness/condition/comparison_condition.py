"""Defines one workflow condition comparison."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from harness.condition.comparison_condition_evidence import ComparisonConditionEvidence
from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_operator import ConditionOperator
from harness.condition.condition_runtime import ConditionRuntime
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_expression import WorkflowExpression
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ComparisonCondition
solid-category: model
solid-spec: [SPEC-037]
solid-description: Represents one type-strict workflow eligibility criterion.
"""


@dataclass(frozen=True)
class ComparisonCondition(ConditionDeclaration):
    reference: WorkflowExpression
    operator: ConditionOperator
    expected: object

    def map_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> ComparisonCondition:
        return replace(self, reference=mapper.map(self.reference, identities))

    def evaluate(
        self,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> ComparisonConditionEvidence:
        return runtime.compare(self, context)
