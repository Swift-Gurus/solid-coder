import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock

import yaml
from argument_validation.flow_argument_fixture import FlowArgumentFixture
from argument_validation.mcp_boundary_fixture_factory import McpBoundaryFixtureFactory
from flow_engine.application import FlowEngineApplication
from flow_engine.flow_tool_registration import FlowToolRegistration
from harness.run.flow_run_orchestrating import FlowRunOrchestrating
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from pipeline.flow_result_renderer_creator import FlowResultRendererCreator
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry

"""
solid-name: FlowArgumentFixtureFactory
solid-category: unit-test
solid-description: Constructs aggregate workflow argument-validation test fixtures.
"""


class FlowArgumentFixtureFactory:
    def make(self, assertions: TestCase, isolated: bool = True) -> FlowArgumentFixture:
        temporary = tempfile.TemporaryDirectory()
        assertions.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        repository = Path(__file__).resolve().parents[4]
        fixture = (
            repository / "testSupport/mcp-server/harness/aggregate/fixtures/fixture-1"
        )
        parameters = yaml.safe_load((fixture / "parameters.yaml").read_text())
        flow = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: root),
            plugin_root=fixture,
        ).build()
        observed = Mock(spec=FlowRunOrchestrating, wraps=flow)
        boundary = McpBoundaryFixtureFactory().make()
        FlowEngineApplication(
            server=boundary.server,
            registration=FlowToolRegistration(
                registry=ToolRegistry(boundary.server),
                tool_callables=FlowToolCallablesAssembler(
                    observed, FlowResultRendererCreator().create()
                ),
            ),
        ).run()
        started = flow.flow_start(
            str(fixture / "workflow.yaml"), parameters, isolated=isolated
        )
        malformed = json.loads(
            (Path(__file__).parent / "fixtures/fixture-1.json").read_text()
        )
        return FlowArgumentFixture(
            boundary,
            flow,
            observed,
            started,
            next(root.rglob("events.jsonl")),
            parameters,
            malformed,
        )
