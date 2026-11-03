"""Provides caller-session context shared by live integration-test backends."""

from typing import ClassVar

from testSupport.harness.session.context.context_reading import LiveTestContextReading
from testSupport.harness.session.context.support_factory import LiveTestContextFactory
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: LiveTestBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Provides the selected live backend and delegates caller identity and flow instruction formatting.
"""


class LiveTestBase:
    _context: ClassVar[LiveTestContextReading] = LiveTestContextFactory().make()
    FLOW_START_TOOL: str
    FLOW_NEXT_TOOL: str

    def flow_execution_instruction(self, workflow_id: str, parameters_json: str) -> str:
        return self._context.instructions(
            workflow_id, parameters_json, self.FLOW_START_TOOL, self.FLOW_NEXT_TOOL
        )

    @property
    def parent_session_id(self) -> str:
        return self._context.identity()

    def live_session_runner(self) -> LiveSessionRunning:
        return self._live_session_runner

    def configure_backend(self, backend: str) -> None:
        selection = self._context.backend(backend)
        self._live_session_runner = selection.runner
        self.FLOW_START_TOOL = selection.start_tool
        self.FLOW_NEXT_TOOL = selection.next_tool
        self.ALLOWED_FLOW_TOOLS = selection.allowed_tools
