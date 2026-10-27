"""Defines the shared marker for declarative workflow conditions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping

from harness.condition.condition_evidence import ConditionEvidence
from harness.condition.condition_runtime import ConditionRuntime
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ConditionDeclaration
solid-category: abstraction
solid-spec: [SPEC-037]
solid-description: Contract for defining typed workflow conditions used by conditional execution.
"""


class ConditionDeclaration(ABC):
    __slots__ = ()

    @abstractmethod
    def map_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> ConditionDeclaration:
        raise NotImplementedError

    @abstractmethod
    def evaluate(
        self,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> ConditionEvidence:
        raise NotImplementedError
