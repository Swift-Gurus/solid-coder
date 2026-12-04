"""Assembles the dedicated flow-engine MCP application."""

from pathlib import Path

from flow_engine.application import FlowEngineApplication
from flow_engine.flow_tool_registration import FlowToolRegistration
from pipeline.flow_result_renderer_creating import FlowResultRendererCreating
from pipeline.flow_run_creating import FlowRunCreating
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry
from transport.mcp_server_factory import MCPServerFactory

_INSTRUCTIONS = (
    "Start with flow_start and submit parent outputs with flow_next. "
    "Launch each distinct delegation_id concurrently in a native subagent using its exact call; "
    "reoffers reuse IDs. Each worker must pass its returned child run_id to flow_next. "
    "Continue independent parent work. Report launch failures in flow_next.delegation_failures "
    "with delegation_id and reason. On waiting, call flow_next without outputs after the specified "
    "delay. Continue until your run is terminal."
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
        server = MCPServerFactory().build(
            "solid-coder-flow-engine",
            "1.0.0",
            instructions=_INSTRUCTIONS,
        )
        return FlowEngineApplication(
            server=server,
            registration=FlowToolRegistration(
                registry=ToolRegistry(server),
                tool_callables=FlowToolCallablesAssembler(
                    flow_run=self._flow_run_creator.create(server),
                    result_renderer=self._flow_renderer_creator.create(),
                ),
            ),
        )
