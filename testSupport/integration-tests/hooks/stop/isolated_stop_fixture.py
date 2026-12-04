"""Assembles existing runtime collaborators for isolated Stop regressions."""

from pathlib import Path

import pytest
from argument_validation.mcp_boundary_fixture_factory import McpBoundaryFixtureFactory
from flow_engine.application import FlowEngineApplication
from flow_engine.flow_tool_registration import FlowToolRegistration
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from hooks.support.hook_utils import solid_coder_project_dir
from isolated_stop_case import IsolatedStopCase
from pipeline.flow_result_renderer_creator import FlowResultRendererCreator
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry
from stop_process_client import StopProcessClient

"""
solid-name: create_isolated_stop_case
solid-category: unit-test
solid-description: Provides isolated workflow stopping scenarios.
"""


@pytest.fixture(name="isolated_stop_case")
def create_isolated_stop_case(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    plugin = Path(__file__).resolve().parents[4]
    runs = RunsBaseDirResolver(project_dir_fn=lambda: solid_coder_project_dir(tmp_path))
    flow = FlowRunOrchestratorFactory(
        base_dir_resolver=runs,
        plugin_root=plugin,
        session_reader=StaticSessionIdReader("parent"),
    ).build()
    boundary = McpBoundaryFixtureFactory().make()
    FlowEngineApplication(
        server=boundary.server,
        registration=FlowToolRegistration(
            registry=ToolRegistry(boundary.server),
            tool_callables=FlowToolCallablesAssembler(
                flow, FlowResultRendererCreator().create()
            ),
        ),
    ).run()
    return IsolatedStopCase(
        flow=flow,
        workflow=str(
            plugin
            / "testSupport/integration-tests/hooks/stop/transition_enforcement/fixtures/fixture-1/workflow.yaml"
        ),
        isolated_runs=runs.resolve() / "subagents",
        client=StopProcessClient(tmp_path, plugin),
        mcp=boundary.client,
    )
