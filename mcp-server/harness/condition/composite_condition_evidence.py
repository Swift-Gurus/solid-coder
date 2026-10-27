"""Defines audit evidence for one composed workflow condition."""

from __future__ import annotations

from typing import Literal

from harness.condition.comparison_condition_evidence import ComparisonConditionEvidence
from pydantic import BaseModel, ConfigDict

"""
solid-name: CompositeConditionEvidence
solid-category: model
solid-spec: [SPEC-037]
solid-description: Captures the evaluated child evidence and outcome of one composed workflow condition.
"""


class CompositeConditionEvidence(BaseModel):
    model_config = ConfigDict(frozen=True)

    kind: Literal["all", "any", "not"]
    children: list[ComparisonConditionEvidence | CompositeConditionEvidence]
    matched: bool


CompositeConditionEvidence.model_rebuild()
