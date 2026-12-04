"""Reads a normalized review artifact from a resolved run directory."""

from pathlib import Path
from typing import Protocol

from harness.review.review_result import ReviewResult
from harness.review.review_result_path import REVIEW_RESULT_PATH

"""
solid-name: ReviewResultArtifactReading
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reading a validated aggregate review artifact from its resolved workflow run.
"""


class ReviewResultArtifactReading(Protocol):
    def read(self, directory: Path) -> ReviewResult: ...


"""
solid-name: ReviewResultArtifactReader
solid-category: service
solid-spec: [SPEC-080]
solid-description: Reads the deterministic aggregate review from its canonical run-relative path.
"""


class ReviewResultArtifactReader(ReviewResultArtifactReading):
    def read(self, directory: Path) -> ReviewResult:
        return ReviewResult.model_validate_json(
            (directory / REVIEW_RESULT_PATH).read_text(encoding="utf-8")
        )
