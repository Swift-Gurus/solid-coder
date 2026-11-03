"""Declares the Codex model profile for reusable integration-test contracts."""

from typing import ClassVar

from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.live_test_base import LiveTestBase

"""
solid-name: CodexTestBase
solid-category: unit-test
solid-description: Supplies the Codex model-profile selection shared by live flow-engine and principle health-check integration tests.
"""


class CodexTestBase(LiveTestBase):
    MODEL_PROFILE: ClassVar[str] = "codex"
    FLOW_START_TOOL: ClassVar[str] = "flow_start"
    FLOW_NEXT_TOOL: ClassVar[str] = "flow_next"
    ALLOWED_FLOW_TOOLS: ClassVar[str] = (
        "mcp__solid-coder-flow-engine__flow_start,"
        "mcp__solid-coder-flow-engine__flow_next"
    )

    def live_session_runner(self) -> LiveSessionRunning:
        return CodexLiveSessionRunnerFactory().make()
