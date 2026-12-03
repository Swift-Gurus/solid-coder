"""Checks model-authored tool calls in a parallel review driver trace."""

import json
import re

_TIMER = re.compile(r"\b(?:setTimeout|setInterval|sleep|usleep|nanosleep)\s*(?:\(|\d)")

"""
solid-name: ParallelReviewDriverTools
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Verifies parent model calls avoid timers and request fresh native worker threads.
"""


class ParallelReviewDriverTools:
    def verify(self, trace: list[dict], mode: str) -> None:
        for event in trace:
            payload = event.get("payload", {})
            if event.get("type") != "response_item" or payload.get("type") not in {
                "function_call",
                "custom_tool_call",
            }:
                continue
            name = payload["name"]
            command = payload.get("input", payload.get("arguments", ""))
            assert name not in {"sleep", "timer", "set_timeout", "wait_seconds"} and (
                name not in {"exec", "exec_command", "shell", "bash", "python"}
                or not _TIMER.search(command)
            ), f"Parent used a timer: {name}"
            if payload.get("namespace") != "collaboration":
                continue
            assert name != "list_agents", "Parent polled native worker status"
            if name == "wait_agent":
                assert mode == "subagent", "Session review polled the native host"
            if name == "spawn_agent":
                assert mode == "subagent", "Session review spawned a native worker"
                assert json.loads(command).get("fork_turns") == "none", (
                    "Native review requires spawn_agent fork_turns='none'"
                )
