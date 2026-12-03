"""Checks source delivery in the first response to each accepted worker."""

from collections.abc import Callable

from parallel_delegation.configured_delegation_trace_calls import (
    ConfiguredDelegationTraceCalls,
)
from parallel_delegation.configured_delegation_trace_reader import (
    ConfiguredDelegationTraceReader,
)

_WORKFLOW = "mcp__solid_coder_flow_engine"

"""
solid-name: ParallelReviewWorkerTrace
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Uses accepted delegation identities to verify the first captured worker response includes the exact prepared source.
"""


class ParallelReviewWorkerTrace:
    def __init__(
        self,
        traces: ConfiguredDelegationTraceReader,
        calls: ConfiguredDelegationTraceCalls,
        decode: Callable[[object], dict],
    ) -> None:
        self._traces = traces
        self._calls = calls
        self._decode = decode

    def verify(
        self,
        traces: list[list[dict]],
        driver: list[dict],
        records: list[dict],
        events: list[dict],
        mode: str,
    ) -> None:
        (prepared,) = (
            event["outputs"]
            for event in events
            if event["event"] == "step_completed"
            and (event.get("local_step_id") or event.get("step_id")) == "prepare_review"
        )
        sources = {
            None: prepared["review_file"]["target"]["code"],
            **{
                unit["target"]["identity"]: unit["target"]["code"]
                for unit in prepared["units"]
            },
        }
        driver_id = self._traces.metadata(driver)["id"]
        launcher = driver_id if mode == "subagent" else None
        launched_paths = {
            self._decode(output).get("task_name")
            for _, _, output in self._calls.calls(
                driver, "spawn_agent", "collaboration"
            )
        }
        workers = set()
        for record in records:
            trace = self._traces.child_trace(traces, record, launcher)
            metadata = self._traces.metadata(trace)
            workers.add(metadata["id"])
            if launcher is not None:
                assert not metadata.get("forked_from_id"), (
                    "Worker inherited turn history"
                )
                assert self._traces.native_spawn(trace)["agent_path"] in launched_paths
            arguments, _, output = self._calls.calls(trace, "flow_start", _WORKFLOW)[0]
            response = self._decode(output)
            assert arguments.get("delegation_id") == record["delegation_id"]
            assert response.get("run_id") == record["child_run_id"]
            item = record["result"]["item"]
            source = sources[item["target"]["identity"] if item else None]
            assert source and response["instructions"].count(source) == 1, (
                f"{record['instance_id']} did not receive the exact prepared source once "
                "in its first flow_start response"
            )
        assert driver_id not in workers and len(workers) == len(records), (
            "Expected a distinct Codex worker trace for each accepted delegation"
        )
