"""Carries one routing classification scenario."""

from dataclasses import dataclass

"""
solid-name: ClassificationCase
solid-category: model
solid-spec: [SPEC-077]
solid-description: Carries expected classification and branch outcomes for one flow routing scenario.
"""


@dataclass(frozen=True)
class ClassificationCase:
    text: str
    expected_category: str
    completed_branch: str
    skipped_branch: str
    expected_sentence: str
