"""Loads authoritative aggregate review results from flow-run storage."""

from pathlib import Path

from harness.review.review_result import ReviewResult
from harness.review.review_result_artifact_reader import ReviewResultArtifactReading
from harness.run.isolated_run_paths import ISOLATED_RUNS_DIRNAME
from harness.run.runs_base_dir_resolving import RunsBaseDirResolving

"""
solid-name: FlowReviewResultReader
solid-category: service
solid-spec: [SPEC-036, SPEC-039]
solid-description: Loads and validates the aggregate review result for one identified flow run.
"""


class FlowReviewResultReader:
    def __init__(
        self,
        base_directory: RunsBaseDirResolving,
        artifacts: ReviewResultArtifactReading,
    ) -> None:
        self._base_directory = base_directory
        self._artifacts = artifacts

    def read(self, run_id: str) -> ReviewResult:
        if not run_id or Path(run_id).name != run_id:
            raise ValueError("Run ID must be a non-empty path component")
        run_directory = self._base_directory.resolve() / ISOLATED_RUNS_DIRNAME / run_id
        return self._artifacts.read(run_directory)
