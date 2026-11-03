"""Carries the selected runner and flow tool names."""

from dataclasses import dataclass

from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: LiveBackendSelection
solid-category: value
solid-spec: [SPEC-077]
solid-description: Carries the live backend runner and its flow invocation tool names.
"""


@dataclass(frozen=True)
class LiveBackendSelection:
    runner: LiveSessionRunning
    start_tool: str
    next_tool: str
    allowed_tools: str
