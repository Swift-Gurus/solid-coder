"""
solid-name: FlowStartResult
solid-category: model
solid-spec: [SPEC-031]
solid-description: Represents the result of starting a flow execution.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.delegation.delegation_start_call import DelegationStartCall
from harness.delegation.delegation_wait import DelegationWait
from harness.step.step_result import StepResult


@dataclass(frozen=True)
class FlowStartResult:
    run_id: str
    steps: list[StepResult]
    error: str | None = None
    isolated: bool = False
    status: str | None = None
    delegations: list[DelegationStartCall] = field(default_factory=list)
    wait: DelegationWait | None = None
