"""Correlates native host threads and exact workflow RPCs from captured Codex events."""

import json
from pathlib import Path

from parallel_delegation.configured_delegation_audit import ConfiguredDelegationAudit

_WORKFLOW_NAMESPACE = "mcp__solid_coder_flow_engine"

"""
solid-name: ConfiguredDelegationTraceAudit
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Verifies separate Codex threads claim the offered IDs and advance only their assigned workflow runs.
"""


class ConfiguredDelegationTraceAudit:
    def verify(self, owner: Path, mode: str, artifacts: Path) -> dict:
        traces = [
            [json.loads(line) for line in path.read_text().splitlines()]
            for path in (artifacts / "codex-runtime/sessions").rglob("rollout-*.jsonl")
        ]
        assert traces, f"No Codex session traces at {artifacts}"
        outer = self._root_driver(traces, self._started_id(owner))
        coordinator = outer
        if mode == "nested":
            (relationship,) = self._accepted(owner)
            owner = owner / relationship["log_dir"]
            coordinator = self._child_trace(traces, relationship, None)
            assert self._metadata(coordinator)["id"] != self._metadata(outer)["id"]
        leaves = self._accepted(owner)
        assert len(leaves) == 2
        launcher = self._metadata(coordinator)["id"] if mode != "session" else None
        workers = [self._child_trace(traces, record, launcher) for record in leaves]
        worker_ids = [self._metadata(trace)["id"] for trace in workers]
        assert len(set(worker_ids)) == 2
        if launcher is not None:
            launched_paths = {
                self._decoded(output).get("task_name")
                for _, _, output in self._calls(
                    coordinator, "spawn_agent", "collaboration"
                )
            }
            assert {
                self._metadata(trace)["source"]["subagent"]["thread_spawn"][
                    "agent_path"
                ]
                for trace in workers
            } <= launched_paths
        elif mode == "session":
            assert not self._calls(outer, "spawn_agent", "collaboration")
        for trace, record in zip(workers, leaves):
            advances = [
                args["outputs"]
                for args, _, outcome in self._calls(
                    trace, "flow_next", _WORKFLOW_NAMESPACE
                )
                if args.get("run_id") == record["child_run_id"]
                and args.get("outputs")
                and self._decoded(outcome).get("status") in {"ready", "done"}
            ]
            assert [tuple(value) for value in advances] == [("begin-1",), ("finish-1",)]
        return {
            "driver_thread_id": self._metadata(outer)["id"],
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

    def _root_driver(self, traces: list[list[dict]], run_id: str) -> list[dict]:
        (trace,) = [
            trace
            for trace in traces
            if self._metadata(trace).get("source") == "exec"
            and any(
                args.get("run_id") == run_id
                and "report-1" in args.get("outputs", {})
                and self._decoded(outcome).get("status") == "done"
                for args, _, outcome in self._calls(
                    trace, "flow_next", _WORKFLOW_NAMESPACE
                )
            )
        ]
        return trace

    def _child_trace(
        self,
        traces: list[list[dict]],
        record: dict,
        launcher: str | None,
    ) -> list[dict]:
        (trace,) = [
            trace
            for trace in traces
            if self._metadata(trace).get("forked_from_id") == launcher
            and any(
                args.get("delegation_id") == record["delegation_id"]
                and args.get("flow") == record["flow"]
                and args.get("isolated") is True
                and self._decoded(result).get("run_id") == record["child_run_id"]
                for args, _, result in self._calls(
                    trace, "flow_start", _WORKFLOW_NAMESPACE
                )
            )
        ]
        return trace

    def _calls(
        self, trace: list[dict], name: str, namespace: str
    ) -> list[tuple[dict, str, object]]:
        payloads = [
            event["payload"] for event in trace if event.get("type") == "response_item"
        ]
        outputs = {
            payload["call_id"]: payload["output"]
            for payload in payloads
            if payload.get("type") == "function_call_output"
        }
        return [
            (
                json.loads(payload["arguments"]),
                payload["call_id"],
                outputs[payload["call_id"]],
            )
            for payload in payloads
            if payload.get("type") == "function_call"
            and payload.get("name") == name
            and payload.get("namespace") == namespace
            and payload.get("call_id") in outputs
        ]

    def _decoded(self, output: object) -> dict:
        if isinstance(output, list):
            texts = [
                entry["text"] for entry in output if entry.get("type") == "input_text"
            ]
        else:
            texts = [output]
        for text in texts:
            if isinstance(text, str) and text.lstrip().startswith("{"):
                return json.loads(text)
        return {}

    def _metadata(self, trace: list[dict]) -> dict:
        return next(
            event["payload"] for event in trace if event["type"] == "session_meta"
        )

    def _started_id(self, directory: Path) -> str:
        return next(
            event["run_id"]
            for event in ConfiguredDelegationAudit().events(directory)
            if event["event"] == "run_started"
        )

    def _accepted(self, directory: Path) -> list[dict]:
        return [
            event
            for event in ConfiguredDelegationAudit().events(directory)
            if event["event"] == "delegation_accepted"
        ]
