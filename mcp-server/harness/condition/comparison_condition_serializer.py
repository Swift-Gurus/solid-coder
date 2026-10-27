"""Serializes one workflow comparison condition."""

from __future__ import annotations

from harness.condition.comparison_condition import ComparisonCondition
from harness.condition.condition_serializing import ConditionSerializing
from harness.condition.condition_variant_serializing import ConditionVariantSerializing

"""
solid-name: ComparisonConditionSerializer
solid-category: boundary
solid-spec: [SPEC-037]
solid-description: Serializes a comparison condition into durable reversible data.
"""


class ComparisonConditionSerializer(ConditionVariantSerializing[ComparisonCondition]):
    def serialize(
        self,
        condition: ComparisonCondition,
        nested_serializer: ConditionSerializing,
    ) -> dict[str, object]:
        return {
            "ref": f"{{{{{condition.reference.value}}}}}",
            condition.operator.value: condition.expected,
        }
