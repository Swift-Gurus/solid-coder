"""Serializes a disjunction of workflow conditions."""

from __future__ import annotations

from harness.condition.any_condition import AnyCondition
from harness.condition.condition_serializing import ConditionSerializing
from harness.condition.condition_variant_serializing import ConditionVariantSerializing

"""
solid-name: AnyConditionSerializer
solid-category: boundary
solid-spec: [SPEC-037]
solid-description: Converts disjunctive workflow conditions into a durable reversible representation.
"""


class AnyConditionSerializer(ConditionVariantSerializing[AnyCondition]):
    def serialize(
        self,
        condition: AnyCondition,
        nested_serializer: ConditionSerializing,
    ) -> dict[str, object]:
        return {
            "any": [
                nested_serializer.serialize(nested) for nested in condition.conditions
            ]
        }
