"""Checks parent wait behavior against recorded calls and durable workflow events."""

import json
from collections.abc import Callable
from datetime import datetime

from parallel_delegation.configured_delegation_trace_calls import (
    ConfiguredDelegationTraceCalls,
)
from parallel_delegation.parallel_review_driver_tools import ParallelReviewDriverTools
from parallel_delegation.parallel_review_native_progress import (
    ParallelReviewNativeProgress,
)

_WORKFLOW = "mcp__solid_coder_flow_engine"

"""
solid-name: ParallelReviewParentTrace
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies each live review parent advance is a held join or consumes actual native progress.
"""


class ParallelReviewParentTrace:
    def __init__(
        self,
        calls: ConfiguredDelegationTraceCalls,
        decode: Callable[[object], dict],
        tools: ParallelReviewDriverTools,
        native: ParallelReviewNativeProgress,
    ) -> None:
        self._calls = calls
        self._decode = decode
        self._tools = tools
        self._native = native

    def verify(
        self,
        trace: list[dict],
        events: list[dict],
        initial: dict,
        completions: dict[str, datetime],
        mode: str,
    ) -> None:
        self._tools.verify(trace, mode)
        timestamps = {
            (payload["call_id"], payload["type"]): datetime.fromisoformat(
                event["timestamp"]
            )
            for event in trace
            if (payload := event.get("payload", {})).get("type")
            in {"function_call", "function_call_output"}
        }
        advances = [
            (
                arguments,
                timestamps[call_id, "function_call"],
                timestamps[call_id, "function_call_output"],
                self._decode(output),
            )
            for arguments, call_id, output in self._calls.calls(
                trace, "flow_next", _WORKFLOW
            )
            if arguments.get("run_id") == initial["run_id"]
        ]
        reported = [
            event["payload"]
            for event in trace
            if event.get("type") == "response_item"
            and event["payload"].get("type") == "function_call"
            and event["payload"].get("namespace") == _WORKFLOW
            and event["payload"].get("name") == "flow_next"
            and json.loads(event["payload"]["arguments"]).get("run_id")
            == initial["run_id"]
        ]
        assert len(advances) == len(reported), "Parent advance has no response"
        assert advances and advances[-1][3].get("status") == "done", (
            "Parent trace did not finish the review"
        )
        if mode == "session":
            assert len(advances) == 1 and not advances[0][0].get("outputs"), (
                "Session review must issue exactly one output-free parent join"
            )
            _, _, returned, _ = advances[0]
            assert max(completions.values()) <= returned, (
                "The session join returned before the last child completed"
            )
            return
        self._native.verify(advances, events, initial, completions)
        self._verify_wait_timeouts(trace, timestamps, advances)

    def _verify_wait_timeouts(
        self,
        trace: list[dict],
        timestamps: dict[tuple[str, str], datetime],
        advances: list[tuple[dict, datetime, datetime, dict]],
    ) -> None:
        waits = [
            (
                timestamps[call_id, "function_call"],
                timestamps[call_id, "function_call_output"],
                self._decode(output),
            )
            for _, call_id, output in self._calls.calls(
                trace, "wait_agent", "collaboration"
            )
        ]
        for index, (_, returned, outcome) in enumerate(waits):
            if outcome.get("timed_out") is True:
                following_wait = waits[index + 1][0] if index + 1 < len(waits) else None
                assert any(
                    returned <= requested
                    and (following_wait is None or requested < following_wait)
                    for _, requested, _, _ in advances
                ), (
                    "Parent repeated a native wait after a timeout without collecting progress"
                )
