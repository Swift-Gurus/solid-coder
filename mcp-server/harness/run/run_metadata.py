"""
solid-name: RunMetadata
solid-category: model
solid-spec: [SPEC-031]
solid-description: Represents metadata for a run execution.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.batch.batch_submission_target import BatchSubmissionTarget
from harness.flow.flow_submission_format import FlowSubmissionFormat


@dataclass(frozen=True)
class RunMetadata:
    params: dict
    submission_format: FlowSubmissionFormat = FlowSubmissionFormat.NESTED
    submission_targets: list[BatchSubmissionTarget] = field(default_factory=list)
    presented_submission_ids: tuple[str, ...] | None = None
    parent_run_id: str | None = None
    delegation_id: str | None = None
    assignment_id: str | None = None

    @property
    def presented_targets(self) -> list[BatchSubmissionTarget] | None:
        if self.presented_submission_ids is None:
            return None
        return [
            target
            for target in self.submission_targets
            if target.label in self.presented_submission_ids
        ]

    @property
    def presented_step_ids(self) -> set[str] | None:
        targets = self.presented_targets
        return {target.step_id for target in targets} if targets is not None else None
