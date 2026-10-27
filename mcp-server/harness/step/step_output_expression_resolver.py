"""Resolves workflow step-output expressions."""

from __future__ import annotations

from typing import Any

from harness.expression.expression_evaluating import ExpressionEvaluating
from harness.expression.nested_value_resolving import NestedValueResolving
from harness.interpolation.interpolation_error_creating import (
    InterpolationErrorCreating,
)
from harness.step.step_output_reference_parsing import StepOutputReferenceParsing
from harness.step.step_output_reference_resolving import StepOutputReferenceResolving
from harness.step.step_output_reference_syntax_error import (
    StepOutputReferenceSyntaxError,
)
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: StepOutputExpressionResolver
solid-category: service
solid-spec: [SPEC-030, SPEC-037]
solid-description: Resolves a workflow expression to a recorded step output or one of its nested fields.
"""


class StepOutputExpressionResolver(ExpressionEvaluating):
    def __init__(
        self,
        reference_parser: StepOutputReferenceParsing,
        reference_resolver: StepOutputReferenceResolving,
        error_factory: InterpolationErrorCreating,
        nested_value_resolver: NestedValueResolving,
    ) -> None:
        self._reference_parser = reference_parser
        self._reference_resolver = reference_resolver
        self._error_factory = error_factory
        self._nested_values = nested_value_resolver

    def evaluate(self, expr: str, context: WorkflowRunContext) -> Any:
        try:
            reference = self._reference_parser.parse(expr)
        except StepOutputReferenceSyntaxError:
            raise self._error_factory.create(expr)
        return self._nested_values.resolve(
            self._reference_resolver.resolve(reference, context),
            list(reference.path),
            expr,
        )
