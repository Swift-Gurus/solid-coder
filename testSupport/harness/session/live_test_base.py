"""Provides caller-session context shared by live integration-test backends."""

from __future__ import annotations

import os

from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: LiveTestBase
solid-category: test-support
solid-description: Resolves the real parent session that launched a live test independently from the backend selected for its child session.
"""


class LiveTestBase:
    FLOW_START_TOOL: str
    FLOW_NEXT_TOOL: str

    def flow_execution_instruction(
        self,
        workflow_id: str,
        parameters_json: str,
    ) -> str:
        return (
            f"Call {self.FLOW_START_TOOL} with flow={workflow_id!r} and params "
            f"equal to this JSON: {parameters_json}. "
            "Follow the instructions and submission schema returned by MCP "
            f"using {self.FLOW_NEXT_TOOL} until the flow reaches done, failed, "
            "or timed out. Do not edit files."
        )

    @property
    def parent_session_id(self) -> str:
        claude_session_id = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        if claude_session_id:
            return claude_session_id

        codex_thread_id = os.environ.get("CODEX_THREAD_ID", "")
        if codex_thread_id:
            return codex_thread_id

        raise RuntimeError(
            "Live tests require CLAUDE_CODE_SESSION_ID or CODEX_THREAD_ID"
        )

    def live_session_runner(self) -> LiveSessionRunning:
        return self._live_session_runner

    def configure_backend(self, backend: str) -> None:
        from testSupport.harness.session.claude_live_session_runner import (
            ClaudeLiveSessionRunner,
        )
        from testSupport.harness.session.codex_live_session_runner import (
            CodexLiveSessionRunner,
        )

        runners = {"codex": CodexLiveSessionRunner, "claude": ClaudeLiveSessionRunner}
        self._live_session_runner = runners[backend]()
        self.FLOW_START_TOOL = "flow_start"
        self.FLOW_NEXT_TOOL = "flow_next"
        prefix = (
            "mcp__solid-coder-flow-engine__"
            if backend == "codex"
            else "mcp__plugin_solid-coder_flow-engine__"
        )
        self.ALLOWED_FLOW_TOOLS = prefix + "flow_start," + prefix + "flow_next"
