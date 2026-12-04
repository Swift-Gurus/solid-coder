"""
solid-name: FlowRunOrchestrator
solid-category: service
solid-spec: [SPEC-031]
solid-description: Orchestrates flow runs with operations for starting, stepping, status monitoring, and lock clearing.
"""

from __future__ import annotations

from harness.delegation.delegation_settlement import DelegationSettling
from harness.delegation.subagent.subagent_launch_failure import SubagentLaunchFailure
from harness.flow.flow_next_result import FlowNextResult
from harness.flow.flow_start_result import FlowStartResult
from harness.flow.flow_starting import FlowStarting
from harness.flow.flow_status_reading import FlowStatusReading
from harness.flow.flow_status_result import FlowStatusResult
from harness.flow.flow_stepping import FlowStepping
from harness.run.active_run_lock_clearing import ActiveRunLockClearing


class FlowRunOrchestrator:
    def __init__(
        self,
        starter: FlowStarting,
        stepper: FlowStepping,
        status_reader: FlowStatusReading,
        lock_clearer: ActiveRunLockClearing,
        settlement: DelegationSettling | None = None,
    ) -> None:
        self._starter = starter
        self._stepper = stepper
        self._status_reader = status_reader
        self._lock_clearer = lock_clearer
        self._settlement = settlement

    def flow_start(
        self,
        flow: str,
        params: dict | None = None,
        isolated: bool = False,
        delegation_id: str | None = None,
    ) -> FlowStartResult:
        if delegation_id is None:
            return self._starter.flow_start(flow, params, isolated)
        return self._starter.flow_start(
            flow, params, isolated, delegation_id=delegation_id
        )

    def flow_next(
        self,
        outputs: dict | None = None,
        run_id: str | None = None,
        delegation_failures: list[SubagentLaunchFailure] | None = None,
    ) -> FlowNextResult:
        if delegation_failures is None:
            return self._stepper.flow_next(outputs, run_id)
        return self._stepper.flow_next(
            outputs, run_id, delegation_failures=delegation_failures
        )

    def flow_status(self, run_id: str | None = None) -> FlowStatusResult:
        return self._status_reader.flow_status(run_id)

    def reconcile(self, run_id: str, events_path: str, may_delegate: bool) -> None:
        if self._settlement is not None:
            self._settlement.reconcile(run_id, events_path, may_delegate)

    def flow_clear_lock(self, run_id: str) -> str:
        return self._lock_clearer.clear(run_id)
