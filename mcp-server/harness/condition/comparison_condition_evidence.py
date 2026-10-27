"""Defines audit evidence for one workflow condition comparison."""

from typing import Literal

from harness.condition.condition_operator import ConditionOperator
from harness.condition.resolved_condition_value import ResolvedConditionValue
from pydantic import BaseModel, ConfigDict

"""
solid-name: ComparisonConditionEvidence
solid-category: model
solid-spec: [SPEC-037]
solid-description: Captures the operands and outcome of one workflow condition comparison.
"""


class ComparisonConditionEvidence(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: Literal["comparison"] = "comparison"
    reference: str
    operator: ConditionOperator
    expected: object
    actual: ResolvedConditionValue
    matched: bool
