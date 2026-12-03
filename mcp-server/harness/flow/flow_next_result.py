from __future__ import annotations

from dataclasses import dataclass, field

from harness.delegation.delegation_start_call import DelegationStartCall
from harness.delegation.delegation_wait import DelegationWait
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
    delegations: list[DelegationStartCall] = field(default_factory=list)
    wait: DelegationWait | None = None
