"""Correlates the live parallel review's Codex traces with its persisted run."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from parallel_delegation.configured_delegation_trace_matcher import (
    ConfiguredDelegationTraceMatcher,
)
from parallel_delegation.configured_delegation_trace_reader import (
    ConfiguredDelegationTraceReader,
)
from parallel_delegation.parallel_review_parent_trace import ParallelReviewParentTrace
from parallel_delegation.parallel_review_worker_trace import ParallelReviewWorkerTrace

"""
solid-name: ParallelReviewTraceAudit
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Matches real review participants by durable run identity and verifies each receives its prepared source at launch.
"""


class ParallelReviewTraceAudit:
    def __init__(
        self,
        read_events: Callable[[Path], list[dict]],
        load: Callable[[Path], list[list[dict]]],
        matcher: ConfiguredDelegationTraceMatcher,
        traces: ConfiguredDelegationTraceReader,
        parent: ParallelReviewParentTrace,
        workers: ParallelReviewWorkerTrace,
    ) -> None:
        self._read_events = read_events
        self._load = load
        self._matcher = matcher
        self._traces = traces
        self._parent = parent
        self._workers = workers

    def verify(self, owner: Path, artifacts: Path, initial: dict) -> None:
        events = self._read_events(owner / "events.jsonl")
        (run_id,) = (
            event["run_id"] for event in events if event["event"] == "run_started"
        )
        assert initial["run_id"] == run_id
        records = [event for event in events if event["event"] == "delegation_accepted"]
        (mode,) = {record["worker_mode"] for record in records}
        traces = self._load(artifacts)
        driver = self._matcher.find(
            traces,
            lambda trace: self._traces.metadata(trace).get("source") == "exec",
            "flow_next",
            lambda args, _result: args.get("run_id") == run_id,
        )
        completions = {
            record["delegation_id"]: self._completed_at(owner, record)
            for record in records
        }
        self._parent.verify(driver, events, initial, completions, mode)
        self._workers.verify(traces, driver, records, events, mode)

    def _completed_at(self, owner: Path, record: dict) -> datetime:
        child = self._read_events(owner / record["log_dir"] / "events.jsonl")
        (event,) = (
            event
            for event in child
            if event["event"] == "run_completed"
            and event["run_id"] == record["child_run_id"]
        )
        return datetime.fromisoformat(event["ts"])
