"""Carries the prepared source and audit scope for a legacy comparison."""

from dataclasses import dataclass
from pathlib import Path

from testSupport.harness.principle.models import ModelProfile
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)

"""
solid-name: PreparedLegacyComparison
solid-category: model
solid-spec: [SPEC-077]
solid-description: Carries the prepared source, model profile and isolated audit scope for a legacy comparison.
"""


@dataclass(frozen=True)
class PreparedLegacyComparison:
    source_project: ReviewComparisonSourceProject
    artifact_directory: Path
    profile: ModelProfile
    health_root: Path
    before: frozenset[Path]
