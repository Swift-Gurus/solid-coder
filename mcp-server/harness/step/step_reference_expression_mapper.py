"""Maps step identities while preserving the rest of an expression."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Protocol

from harness.step.step_output_reference_parsing import StepOutputReferenceParsing
from harness.step.step_output_reference_syntax_error import (
    StepOutputReferenceSyntaxError,
)
from harness.workflow.workflow_expression import WorkflowExpression

"""
solid-name: StepReferenceExpressionMapping
solid-category: abstraction
solid-description: Contract for mapping step identities in expressions without changing nested output access or other reference scopes.
"""


class StepReferenceExpressionMapping(Protocol):
    def map(
        self, expression: WorkflowExpression, identities: Mapping[str, str]
    ) -> WorkflowExpression: ...


"""
solid-name: StepReferenceExpressionMapper
solid-category: service
solid-description: Rewrites known step identities in typed expressions while preserving nested fields and references outside the mapped scope.
"""


class StepReferenceExpressionMapper(StepReferenceExpressionMapping):
    def __init__(self, parser: StepOutputReferenceParsing) -> None:
        self._parser = parser

    def map(
        self, expression: WorkflowExpression, identities: Mapping[str, str]
    ) -> WorkflowExpression:
        try:
            reference = self._parser.parse(expression.value)
        except StepOutputReferenceSyntaxError:
            return expression
        identity = identities.get(reference.step_id)
        if identity is None:
            return expression
        return replace(reference, step_id=identity).expression
