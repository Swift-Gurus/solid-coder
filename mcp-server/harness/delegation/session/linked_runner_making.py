from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from health.llm.claude_runner import ClaudeRunning

"""
solid-name: LinkedRunnerMaking
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for creating a scoped runner for one linked child workflow.
"""


class LinkedRunnerMaking(Protocol):
    def make_linked_runner(
        self,
        *,
        run_id: str,
        mcp_config: str,
        allowed_tools: str,
        cwd: str,
        native_subagent_limit: int,
    ) -> ClaudeRunning: ...
