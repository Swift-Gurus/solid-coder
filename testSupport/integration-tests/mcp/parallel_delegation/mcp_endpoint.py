"""Builds independent MCP clients targeting the same persisted workflow state."""

from collections.abc import Callable
from pathlib import Path
from time import time

from argument_validation.mcp_boundary_fixture_factory import McpBoundaryFixtureFactory
from flat_review.response_decoder import ReviewResponseDecoder
from flow_engine.flow_tool_registration import FlowToolRegistration
from harness.flow.flow_result_json_renderer import FlowResultJsonRenderer
from harness.flow.flow_status_response_renderer import FlowStatusResponseRenderer
from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.session_delegate_running import SessionDelegateRunning
from harness.session.static_session_id_reader import StaticSessionIdReader
from hooks.support.hook_utils import solid_coder_project_dir
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry


class DelegationMcpEndpoint:
    def __init__(
        self,
        project: Path,
        session_id: str,
        runner: SessionDelegateRunning | None = None,
        clock: Callable[[], float] = time,
    ) -> None:
        boundary = McpBoundaryFixtureFactory().make()
        flow = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(
                project_dir_fn=lambda: solid_coder_project_dir(project)
            ),
            plugin_root=project,
            project_directory=ProjectDirectory(path=project),
            session_reader=StaticSessionIdReader(session_id),
            session_delegate_runner=runner,
            session_delegate_max_workers=2,
            delegation_clock=clock,
        ).build()
        FlowToolRegistration(
            ToolRegistry(boundary.server),
            FlowToolCallablesAssembler(flow, FlowResultJsonRenderer()),
        ).register_all()
        self._client = boundary.client
        self._decoder = ReviewResponseDecoder()
        self._flow = flow

    def call(self, tool: str, arguments: dict) -> dict:
        response = self._client.call(tool, arguments)
        return self._decoder.decode(response["result"], tool)

    def next(self, run_id: str | None, outputs: dict | None = None) -> dict:
        arguments: dict = {"run_id": run_id} if run_id is not None else {}
        if outputs is not None:
            arguments["outputs"] = outputs
        return self.call("flow_next", arguments)

    def status(self, run_id: str) -> dict:
        return FlowStatusResponseRenderer().render(self._flow.flow_status(run_id))
