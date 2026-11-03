"""Carries one legacy comparison's configured expectations."""

from dataclasses import dataclass
from pathlib import Path

"""
solid-name: LegacyComparisonSettings
solid-category: model
solid-spec: [SPEC-077]
solid-description: Defines rule and prompt expectations for a legacy review comparison.
"""


@dataclass(frozen=True)
class LegacyComparisonSettings:
    model_profile: str
    artifact_scenario: str
    fixture: Path | None
    expected_rule: object | None
    expected_unit_name: str
    rule_ids: list[str]
    prompt_markers: list[str]
