"""Defines disjunction of workflow conditions."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from harness.condition.composite_condition_evidence import CompositeConditionEvidence
from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_runtime import ConditionRuntime
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: AnyCondition
solid-category: model
solid-spec: [SPEC-037]
solid-description: Represents workflow eligibility satisfied by any nested criterion.
"""


@dataclass(frozen=True)
class AnyCondition(ConditionDeclaration):
    conditions: tuple[ConditionDeclaration, ...]

    def map_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> AnyCondition:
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
            if evidence.matched:
                return CompositeConditionEvidence(
                    kind="any",
                    children=children,
                    matched=True,
                )
        return CompositeConditionEvidence(
            kind="any",
            children=children,
            matched=False,
        )
