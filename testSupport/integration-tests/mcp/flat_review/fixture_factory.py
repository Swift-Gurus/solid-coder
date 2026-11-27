import tempfile
from pathlib import Path
from unittest import TestCase

from argument_validation.mcp_boundary_fixture_factory import McpBoundaryFixtureFactory
from flat_review.response_decoder import ReviewResponseDecoder
from flat_review.review_fixture import FlatReviewFixture
from flow_engine.flow_tool_registration import FlowToolRegistration
from gate_review_input_builder import GateReviewInputBuilder
from harness.flow.flow_result_json_renderer import FlowResultJsonRenderer
from harness.flow.flow_submission_format import FlowSubmissionFormat
from harness.project_context import ProjectDirectory
from harness.run.flow_run_orchestrator_factory import FlowRunOrchestratorFactory
from harness.run.runs_base_dir_resolver import RunsBaseDirResolver
from harness.session.static_session_id_reader import StaticSessionIdReader
from pipeline.flow_result_renderer_creator import FlowResultRendererCreator
from pipeline.flow_tool_callables_assembler import FlowToolCallablesAssembler
from pipeline.tool_registry import ToolRegistry
from review.review_operation_registrations_factory import (
    ReviewOperationRegistrationsFactory,
)
from source.source_operation_registrations_factory import (
    SourceOperationRegistrationsFactory,
)

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_review.gate.gate_fixture_context_factory import (
    GateFixtureContextFactory,
)
from testSupport.harness.live_review.gate.live_gate_project_preparation import (
    LiveGateProjectPreparation,
)
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)

"""
solid-name: FlatReviewFixtureFactory
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Assembles prospective review fixture analysis and registered MCP workflow tools for offline tests.
"""


class FlatReviewFixtureFactory:
    def make(self, assertions: TestCase) -> FlatReviewFixture:
        repository = Path(__file__).resolve().parents[4]
        case = GateFixtureContextFactory(repository).make(assertions, "workflow", 1)
        case.SUBMISSION_FORMAT = "flat_array"
        LiveGateProjectPreparation(
            case, ReviewComparisonSourceProject, LiveReviewExpectationLoader()
        ).prepare()
        temporary = tempfile.TemporaryDirectory(prefix="flat-review-runs-")
        assertions.addCleanup(temporary.cleanup)
        runs = Path(temporary.name)
        project = ProjectDirectory(path=case.project.root)
        flow = FlowRunOrchestratorFactory(
            base_dir_resolver=RunsBaseDirResolver(project_dir_fn=lambda: runs),
            plugin_root=repository,
            project_directory=project,
            session_reader=StaticSessionIdReader("offline-flat-review"),
            submission_format=FlowSubmissionFormat.FLAT_ARRAY,
            operation_registrations=[
                *SourceOperationRegistrationsFactory(project_directory=project).make(),
                *ReviewOperationRegistrationsFactory().make(project),
            ],
        ).build()
        boundary = McpBoundaryFixtureFactory().make()
        FlowToolRegistration(
            ToolRegistry(boundary.server),
            FlowToolCallablesAssembler(
                flow, FlowResultJsonRenderer(FlowResultRendererCreator().create())
            ),
        ).register_all()
        parameters = GateReviewInputBuilder().build(
            case.content, str(case.project.review_target), None
        )
        return FlatReviewFixture(
            boundary.client,
            flow,
            parameters.model_dump(mode="json"),
            ReviewResponseDecoder(),
        )
