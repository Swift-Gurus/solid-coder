from dataclasses import dataclass

from harness.flow.flow_next_result import FlowNextResult

"""
solid-name: FlatRetryFlowNextResult
solid-category: model
solid-spec: [SPEC-079]
solid-description: Carries unresolved flat results from the currently presented batch.
"""


@dataclass(frozen=True)
class FlatRetryFlowNextResult(FlowNextResult):
    include_instructions: bool = False
