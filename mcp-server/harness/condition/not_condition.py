"""Defines negation of one workflow condition."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from harness.condition.composite_condition_evidence import CompositeConditionEvidence
from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_runtime import ConditionRuntime
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: NotCondition
solid-category: model
solid-spec: [SPEC-037]
solid-description: Represents workflow eligibility that negates one nested criterion.
"""


@dataclass(frozen=True)
class NotCondition(ConditionDeclaration):
    condition: ConditionDeclaration

    def map_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> NotCondition:
        return replace(
            self, condition=self.condition.map_references(mapper, identities)
        )

    def evaluate(
        self,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> CompositeConditionEvidence:
        child = self.condition.evaluate(runtime, context)
        return CompositeConditionEvidence(
            kind="not",
            children=[child],
            matched=not child.matched,
        )
