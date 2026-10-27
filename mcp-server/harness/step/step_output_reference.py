"""Defines a typed reference to one workflow step output."""

from dataclasses import dataclass
from typing import Annotated

from harness.workflow.workflow_expression import WorkflowExpression
from pydantic import Field

"""
solid-name: StepOutputReference
solid-category: model
solid-spec: [SPEC-030, SPEC-037]
solid-description: Identifies a workflow step output and an optional nested field path selected by an authored expression.
"""


@dataclass(frozen=True)
class StepOutputReference:
    step_id: str
    output_name: str
    path: Annotated[tuple[str, ...], Field(exclude_if=lambda path: not path)] = ()

    @property
    def expression(self) -> WorkflowExpression:
        return WorkflowExpression(
            ".".join(("steps", self.step_id, "outputs", self.output_name, *self.path))
        )
