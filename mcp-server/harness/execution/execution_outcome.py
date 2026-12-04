"""
solid-name: ExecutionOutcome
solid-category: model
solid-spec: [SPEC-031]
solid-description: Represents the outcome of executing a flow's ready steps.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.delegation.delegation_start_call import DelegationStartCall
from harness.delegation.delegation_wait import DelegationWait
from harness.flow.flow_next_result import FlowNextResult
from harness.step.step_result import StepResult


@dataclass(frozen=True)
class ExecutionOutcome:
    steps: list[StepResult] = field(default_factory=list)
    terminal: FlowNextResult | None = None
    error: str | None = None
    delegations: list[DelegationStartCall] = field(default_factory=list)
    wait: DelegationWait | None = None
