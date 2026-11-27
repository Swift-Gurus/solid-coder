from dataclasses import dataclass

from harness.flow.flow_next_result import FlowNextResult

"""
solid-name: FlatRetryFlowNextResult
solid-category: model
solid-spec: [SPEC-079]
solid-description: Carries prior eligible flat addresses with the next workflow work.
"""


@dataclass(frozen=True)
class FlatRetryFlowNextResult(FlowNextResult):
    previous_ids: tuple[str, ...] = ()

    @property
    def previous_submission_ids(self) -> tuple[str, ...]:
        return self.previous_ids
