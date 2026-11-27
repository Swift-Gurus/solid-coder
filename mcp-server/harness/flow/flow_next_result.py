from __future__ import annotations

from dataclasses import dataclass, field

from harness.step.step_result import StepResult

"""
solid-name: FlowNextResult
solid-category: model
solid-spec: [SPEC-031]
solid-description: Carries the current workflow status, ready work and error details.
"""


@dataclass(frozen=True)
class FlowNextResult:
    status: str
    steps: list[StepResult] = field(default_factory=list)
    error: str | None = None

    @property
    def previous_submission_ids(self) -> tuple[str, ...] | None:
        return None
