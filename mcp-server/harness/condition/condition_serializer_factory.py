"""Assembles the durable workflow condition serializer."""

from harness.condition.all_condition_serializer import AllConditionSerializer
from harness.condition.any_condition_serializer import AnyConditionSerializer
from harness.condition.comparison_condition_serializer import (
    ComparisonConditionSerializer,
)
from harness.condition.condition_serializer import ConditionSerializer
from harness.condition.condition_serializing import ConditionSerializing
from harness.condition.not_condition_serializer import NotConditionSerializer
from harness.condition.unsupported_condition_serializer import (
    UnsupportedConditionSerializer,
)


def make_condition_serializer() -> ConditionSerializing:
    return ConditionSerializer(
        comparison_serializer=ComparisonConditionSerializer(),
        all_serializer=AllConditionSerializer(),
        any_serializer=AnyConditionSerializer(),
        not_serializer=NotConditionSerializer(),
        fallback_serializer=UnsupportedConditionSerializer(),
    )
