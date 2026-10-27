"""Compares one typed workflow condition against runtime context."""

from __future__ import annotations

from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.comparison_condition_evidence import ComparisonConditionEvidence
from harness.condition.condition_reference_resolving import ConditionReferenceResolving
from harness.condition.condition_runtime import ConditionRuntime
from harness.condition.condition_value_matching import ConditionValueMatching
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ConditionComparator
solid-category: service
solid-spec: [SPEC-037]
solid-description: Resolves and compares one workflow condition reference.
"""


class ConditionComparator(ConditionRuntime):
    def __init__(
        self,
        reference_resolver: ConditionReferenceResolving,
        value_matcher: ConditionValueMatching,
    ) -> None:
        self._reference_resolver = reference_resolver
        self._value_matcher = value_matcher

    def compare(
        self,
        condition: ComparisonCondition,
        context: WorkflowRunContext,
    ) -> ComparisonConditionEvidence:
        resolved = self._reference_resolver.resolve(condition.reference, context)
        return ComparisonConditionEvidence(
            reference=condition.reference.value,
            operator=condition.operator,
            expected=condition.expected,
            actual=resolved,
            matched=self._value_matcher.matches(
                condition.operator,
                resolved,
                condition.expected,
            ),
        )
