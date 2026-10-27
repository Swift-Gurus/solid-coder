"""Declares aggregate step-schema construction."""

from typing import Protocol

from harness.schema.strict_object_schema import StrictObjectSchema
from harness.step.authored_step_coordinate import AuthoredStepCoordinate

"""
solid-name: AggregateStepSchemaBuilding
solid-category: abstraction
solid-spec: [SPEC-045]
solid-description: Contract for deriving an aggregate step's output schema.
"""


class AggregateStepSchemaBuilding(Protocol):
    def build(self, step: AuthoredStepCoordinate) -> StrictObjectSchema: ...
