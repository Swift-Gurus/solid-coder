"""Defines the empty input of parameter-free protocol workflows."""

from pydantic import BaseModel, ConfigDict

"""
solid-name: EmptyWorkflowParameters
solid-category: model
solid-spec: [SPEC-077]
solid-description: Represents a workflow invocation without input parameters.
"""


class EmptyWorkflowParameters(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
