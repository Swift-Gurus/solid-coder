"""Defines conjunction of workflow conditions."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from harness.condition.composite_condition_evidence import CompositeConditionEvidence
from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_runtime import ConditionRuntime
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: AllCondition
solid-category: model
solid-spec: [SPEC-037]
solid-description: Represents workflow eligibility that requires every nested criterion.
"""


@dataclass(frozen=True)
class AllCondition(ConditionDeclaration):
    conditions: tuple[ConditionDeclaration, ...]

    def map_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> AllCondition:
        return replace(
            self,
            conditions=tuple(
                condition.map_references(mapper, identities)
                for condition in self.conditions
            ),
        )

    def evaluate(
        self,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> CompositeConditionEvidence:
        children = []
        for condition in self.conditions:
            evidence = condition.evaluate(runtime, context)
            children.append(evidence)
            if not evidence.matched:
                return CompositeConditionEvidence(
                    kind="all",
                    children=children,
                    matched=False,
                )
        return CompositeConditionEvidence(
            kind="all",
            children=children,
            matched=True,
        )
