"""Assembles the dedicated flow-engine MCP application."""

from contextvars import ContextVar
from pathlib import Path
from time import sleep

from flow_engine.application import FlowEngineApplication
from flow_engine.flow_tool_registration import FlowToolRegistration
from harness.delegation.subagent.native_subagent_launch_instructions import (
    NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS,
)
from pipeline.flow_result_renderer_creating import FlowResultRendererCreating
from pipeline.flow_run_creating import FlowRunCreating
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry
from stdio.request_cancellation import RequestCancellation
from transport.mcp_server_factory import MCPServerFactory

_INSTRUCTIONS = (
    "Start with flow_start. "
    f"{NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS} "
    "Keep each delegation_id and host handle. Wait for native completion before flow_next without outputs. "
    "Flow_next can hold for session completion. Report launch failures in delegation_failures. Continue until terminal."
)


"""
solid-name: FlowEngineApplicationFactory
solid-category: factory
solid-description: Assembles workflow execution, rendering, registration, and transport capabilities.
"""


class FlowEngineApplicationFactory:
    def __init__(
        self,
        plugin_root: Path,
        flow_run_creator: FlowRunCreating,
        flow_renderer_creator: FlowResultRendererCreating,
    ) -> None:
        self._plugin_root = plugin_root
        self._flow_run_creator = flow_run_creator
        self._flow_renderer_creator = flow_renderer_creator

    def make(self) -> FlowEngineApplication:
        cancellation = RequestCancellation(
            ContextVar("mcp_cancel", default=None), sleep
        )
        server = MCPServerFactory().build(
            "solid-coder-flow-engine",
            "1.0.0",
            instructions=_INSTRUCTIONS,
            request_cancellation=cancellation,
        )
        return FlowEngineApplication(
            server=server,
            registration=FlowToolRegistration(
                registry=ToolRegistry(server),
                tool_callables=FlowToolCallablesAssembler(
                    flow_run=self._flow_run_creator.create(
                        server, wait_cancelled=cancellation.wait
                    ),
                    result_renderer=self._flow_renderer_creator.create(),
                ),
            ),
        )
