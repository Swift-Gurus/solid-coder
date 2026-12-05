from common.mcp_meta import COMPLETE_FLOW_OUTPUT
from flow_engine.delegation_failure_schema import DELEGATION_FAILURES_SCHEMA
from flow_engine.workflow_tools_registering import WorkflowToolsRegistering
from harness.delegation.subagent.native_subagent_launch_instructions import (
    NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS,
    NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS,
)
from pipeline.tool_callables_building import ToolCallablesBuilding
from tool.registration.tool_registering import ToolRegistering

"""
solid-name: FlowToolRegistration
solid-category: service
solid-description: Registers tools for starting and continuing workflows.
"""


class FlowToolRegistration(WorkflowToolsRegistering):
    def __init__(
        self,
        registry: ToolRegistering,
        tool_callables: ToolCallablesBuilding,
        *,
        native_launch_instructions: str = (
            f"{NATIVE_SUBAGENT_LAUNCH_INSTRUCTIONS} {NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS}"
        ),
        result_metadata: dict = COMPLETE_FLOW_OUTPUT,
        delegation_failures_schema: dict = DELEGATION_FAILURES_SCHEMA,
    ) -> None:
        self._registry = registry
        self._tool_callables = tool_callables
        self._native_launch_instructions = native_launch_instructions
        self._result_metadata = result_metadata
        self._delegation_failures_schema = delegation_failures_schema

    def register_all(self) -> None:
        callables = self._tool_callables.build()
        launch_guidance = (
            " If a workflow issues native delegations, follow these launch instructions. "
            f"{self._native_launch_instructions}"
        )
        self._registry.register(
            "flow_start",
            f"Start a named workflow and return its first ready step. Continue it with flow_next.{launch_guidance}",
            {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "flow": {
                        "type": "string",
                        "description": "Workflow ID or explicit workflow YAML path.",
                    },
                    "params": {
                        "type": "object",
                        "description": "Workflow inputs referenced as params by its steps.",
                    },
                    "delegation_id": {
                        "type": "string",
                        "description": "Opaque ID from an issued linked workflow start instruction.",
                    },
                    "isolated": {
                        "type": "boolean",
                        "description": "Use only when a workflow instruction requests an isolated child run.",
                    },
                },
                "required": ["flow"],
            },
            callables["flow_start"],
            meta=self._result_metadata,
        )
        self._registry.register(
            "flow_next",
            "Advance the current workflow by submitting parent outputs, reporting an issued dispatch "
            "failure, or collecting delegated results without outputs. A parallel group can hold "
            f"the request until ready work, a launch offer, or a terminal outcome.{launch_guidance}",
            {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "delegation_failures": self._delegation_failures_schema,
                    "outputs": {
                        "type": "object",
                        "description": "Output object matching the submission shape returned by the current flow instruction. Use its exact assignment IDs and named-output schemas.",
                    },
                    "run_id": {
                        "type": "string",
                        "description": "Run ID returned when flow_start created an isolated run.",
                    },
                },
            },
            callables["flow_next"],
            meta=self._result_metadata,
        )
