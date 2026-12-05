"""Finds the Codex transcripts belonging to the workflow's participants."""

from collections.abc import Callable

from parallel_delegation.configured_delegation_trace_matcher import (
    ConfiguredDelegationTraceMatcher,
)

"""
solid-name: ConfiguredDelegationTraceReader
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Finds the recorded Codex sessions for the driver and linked workflow workers.
"""


class ConfiguredDelegationTraceReader:
    def __init__(
        self,
        matcher: ConfiguredDelegationTraceMatcher,
        metadata: Callable[[list[dict]], dict],
    ) -> None:
        self._matcher = matcher
        self.metadata = metadata

    def root_driver(self, traces: list[list[dict]], run_id: str) -> list[dict]:
        return self._matcher.find(
            traces,
            lambda trace: self.metadata(trace).get("source") == "exec",
            "flow_next",
            lambda args, result: (
                args.get("run_id") == run_id
                and "report-1" in args.get("outputs", {})
                and result.get("status") == "done"
            ),
        )

    def native_spawn(self, trace: list[dict]) -> dict:
        source = self.metadata(trace).get("source")
        return (
            source.get("subagent", {}).get("thread_spawn", {})
            if isinstance(source, dict)
            else {}
        )

    def child_trace(
        self, traces: list[list[dict]], record: dict, launcher: str | None
    ) -> list[dict]:
        return self._matcher.find(
            traces,
            lambda trace: self.native_spawn(trace).get("parent_thread_id") == launcher,
            "flow_start",
            lambda args, result: (
                args.get("delegation_id") == record["delegation_id"]
                and args.get("flow") == record["flow"]
                and args.get("isolated") is True
                and result.get("run_id") == record["child_run_id"]
            ),
        )
