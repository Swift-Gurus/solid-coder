"""Correlates native host threads and exact workflow RPCs from captured Codex events."""

from collections.abc import Callable
from pathlib import Path

from parallel_delegation.configured_delegation_run_events import (
    ConfiguredDelegationRunEvents,
)
from parallel_delegation.configured_delegation_trace_calls import (
    ConfiguredDelegationTraceCalls,
)
from parallel_delegation.configured_delegation_trace_reader import (
    ConfiguredDelegationTraceReader,
)

_WORKFLOW_NAMESPACE = "mcp__solid_coder_flow_engine"

"""
solid-name: ConfiguredDelegationTraceAudit
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies separate Codex threads claim the offered IDs and advance only their assigned workflow runs.
"""


class ConfiguredDelegationTraceAudit:
    def __init__(
        self,
        events: ConfiguredDelegationRunEvents,
        traces: ConfiguredDelegationTraceReader,
        calls: ConfiguredDelegationTraceCalls,
        decode: Callable[[object], dict],
        load: Callable[[Path], list[list[dict]]],
    ) -> None:
        self._events = events
        self._traces = traces
        self._calls = calls
        self._decode = decode
        self._load = load

    def verify(self, owner: Path, mode: str, artifacts: Path) -> dict:
        traces = self._load(artifacts)
        outer = self._traces.root_driver(traces, self._events.started_id(owner))
        coordinator = outer
        if mode == "nested":
            (relationship,) = self._events.accepted(owner)
            owner = owner / relationship["log_dir"]
            coordinator = self._traces.child_trace(traces, relationship, None)
            assert (
                self._traces.metadata(coordinator)["id"]
                != self._traces.metadata(outer)["id"]
            )
        leaves = self._events.accepted(owner)
        assert len(leaves) == 2
        launcher = (
            self._traces.metadata(coordinator)["id"] if mode != "session" else None
        )
        workers = [
            self._traces.child_trace(traces, record, launcher) for record in leaves
        ]
        worker_ids = [self._traces.metadata(trace)["id"] for trace in workers]
        assert len(set(worker_ids)) == 2
        if launcher is not None:
            launches = self._calls.calls(coordinator, "spawn_agent", "collaboration")
            for arguments, _, _ in launches:
                assert arguments.get("fork_turns") == "none", (
                    "Codex spawn_agent must explicitly pass fork_turns='none'"
                )
            launched_paths = {
                self._decode(output).get("task_name") for _, _, output in launches
            }
            assert {
                self._traces.metadata(trace)["source"]["subagent"]["thread_spawn"][
                    "agent_path"
                ]
                for trace in workers
            } <= launched_paths
        elif mode == "session":
            assert not self._calls.calls(outer, "spawn_agent", "collaboration")
        for trace, record in zip(workers, leaves):
            advances = [
                args["outputs"]
                for args, _, outcome in self._calls.calls(
                    trace, "flow_next", _WORKFLOW_NAMESPACE
                )
                if args.get("run_id") == record["child_run_id"]
                and args.get("outputs")
                and self._decode(outcome).get("status") in {"ready", "done"}
            ]
            assert [tuple(value) for value in advances] == [("begin-1",), ("finish-1",)]
        return {
            "driver_thread_id": self._traces.metadata(outer)["id"],
            "native_launcher_thread_id": launcher,
            "workers": [
                {
                    "thread_id": thread_id,
                    "workflow_id": record["flow"],
                    "owner_run_id": record["run_id"],
                    "child_run_id": record["child_run_id"],
                    "delegation_id": record["delegation_id"],
                }
                for thread_id, record in zip(worker_ids, leaves)
            ],
        }
