"""Holds actual MCP child runs open at the session backend boundary."""

import json
import re
from collections.abc import Callable
from pathlib import Path
from queue import Queue
from threading import Condition

from harness.step.step_run_outcome import StepRunOutcome
from parallel_delegation.child_workflow import DelegationChildWorkflow
from parallel_delegation.mcp_endpoint import DelegationMcpEndpoint


class ControlledDelegationSessionWorker:
    def __init__(
        self, project: Path, finish: Callable[[DelegationChildWorkflow], None]
    ) -> None:
        self.arrived: Queue[DelegationChildWorkflow] = Queue()
        self.finished: Queue[str] = Queue()
        self.calls: list[str] = []
        self.peak_active = 0
        self._project = project
        self._finish = finish
        self._condition = Condition()
        self._released: set[str] = set()
        self._active = 0
        self._closed = False

    def run(self, prompt: str) -> StepRunOutcome:
        call = self._start_call(prompt)
        delegation_id = call["arguments"]["delegation_id"]
        with self._condition:
            self.calls.append(delegation_id)
            self._active += 1
            self.peak_active = max(self._active, self.peak_active)
        try:
            endpoint = DelegationMcpEndpoint(self._project, delegation_id)
            started = endpoint.call(call["tool"], call["arguments"])
            child = DelegationChildWorkflow(endpoint, call, started)
            self.arrived.put(child)
            with self._condition:
                assert self._condition.wait_for(
                    lambda: self._closed or child.run_id in self._released,
                    timeout=10,
                ), f"Timed out waiting for release of {child.run_id}"
            self._finish(child)
        finally:
            with self._condition:
                self._active -= 1
                self.finished.put(delegation_id)

        # The parent must publish the authoritative child run's outputs.
        return StepRunOutcome(awaiting_input=False, outputs={})

    def _start_call(self, prompt: str) -> dict:
        decoder = json.JSONDecoder()
        for opening_brace in re.finditer(r"\{", prompt):
            try:
                payload, _ = decoder.raw_decode(prompt[opening_brace.start() :])
            except json.JSONDecodeError:
                continue
            if payload.get("tool") == "flow_start":
                return payload
        raise AssertionError(f"Session launch contains no flow_start call: {prompt}")

    def release(self, child: DelegationChildWorkflow) -> None:
        with self._condition:
            self._released.add(child.run_id)
            self._condition.notify_all()

    def close(self) -> None:
        with self._condition:
            self._closed = True
            self._condition.notify_all()
