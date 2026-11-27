"""Associates one logical operation name with its typed contract and handler."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, TypeVar

from harness.operation.operation_handling import OperationHandling
from harness.template.template_value_renderer_registration import (
    TemplateValueRendererRegistration,
)
from pydantic import BaseModel

OperationInput = TypeVar("OperationInput", bound=BaseModel)
OperationOutput = TypeVar("OperationOutput", bound=BaseModel)


"""
solid-name: OperationRegistration
solid-category: model
solid-spec: [SPEC-010, SPEC-040]
solid-description: Carries one logical operation's typed input, output, and execution capability.
"""


@dataclass(frozen=True)
class OperationRegistration(Generic[OperationInput, OperationOutput]):
    name: str
    input_model: type[OperationInput]
    output_model: type[OperationOutput]
    handler: OperationHandling[OperationInput, OperationOutput]
    template_renderers: list[TemplateValueRendererRegistration] = field(
        default_factory=list
    )
