"""Stores one live review case's invocation and runtime state."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from llm_config import LlmConfig
from source.file_analysis_source import FileAnalysisSource

from testSupport.harness.live_review.assertions.expectation import LiveReviewExpectation
from testSupport.harness.principle.models import ModelProfile
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)

"""
solid-name: LiveGateContext
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Represents isolated live review case inputs and runtime state.
"""


@dataclass
class LiveGateContext:
    PROJECT_ROOT: Path
    MODEL_PROFILE: str
    FIXTURE: Path | None = None
    WORKFLOWS: tuple[str, ...] = ()
    EXPECTATION_PATHS: tuple[Path, ...] = ()
    HEALTH_CHECK_MODE: str = "workflow"
    REVIEW_WORKFLOW_ID: str = "solid-gate-on-write"
    PARALLEL_DELEGATE: str | None = None
    SUBMISSION_FORMAT: str = "nested"
    EXPECTED_DECISION: str = "deny"
    EXPECTED_UNIT_NAMES: list[str] = field(default_factory=list)
    assertions: Any = field(init=False)
    project: ReviewComparisonSourceProject = field(init=False)
    profile: ModelProfile = field(init=False)
    llm: LlmConfig = field(init=False)
    content: str = field(init=False)
    audit: Path = field(init=False)
    artifacts: Path = field(init=False)
    _context_sources: list[FileAnalysisSource] = field(default_factory=list)
    _expectations: list[LiveReviewExpectation] = field(default_factory=list)
    _model_context: str = field(init=False)
    _packaged_rules: bool = field(init=False)
