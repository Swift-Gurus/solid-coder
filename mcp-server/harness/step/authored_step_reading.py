"""Defines the authored-step fields used by aggregate presentation."""

from typing import Protocol

from harness.output.output_spec import OutputSpec

"""
solid-name: AuthoredStepReading
solid-category: abstraction
solid-spec: [SPEC-052]
solid-description: Contract for accessing authored step presentation data.
"""


class AuthoredStepReading(Protocol):
    workflow_id: str
    step_id: str
    prompt: str
    outputs: list[OutputSpec]
    context: str | None
    target: str | None
    shared_prompt: str | None
