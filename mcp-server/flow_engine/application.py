"""Runs the model-facing flow-engine MCP application."""

from flow_engine.workflow_tools_registering import WorkflowToolsRegistering
from stdio.message_transport_running import MessageTransportRunning

"""
solid-name: FlowEngineApplication
solid-category: service
solid-description: Coordinates workflow tool registration and application execution.
"""


class FlowEngineApplication:
    def __init__(
        self,
        server: MessageTransportRunning,
        registration: WorkflowToolsRegistering,
    ) -> None:
        self._server = server
        self._registration = registration

    def run(self) -> None:
        self._registration.register_all()
        self._server.run()
