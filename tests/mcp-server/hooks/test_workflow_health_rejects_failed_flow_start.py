"""Verifies one prospective workflow review contract."""

from importlib import import_module

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture

from harness.flow.flow_start_result import FlowStartResult

"""
solid-name: TestWorkflowRejectsFailedFlowStart
solid-category: unit-test
solid-description: Verifies prospective review coordination.
"""


class TestWorkflowRejectsFailedFlowStart(WorkflowHealthCheckerFixture):
    __test__ = True

    def test_rejects_failed_flow_start(self) -> None:
        self.flow.flow_start.return_value = FlowStartResult(
            run_id="",
            steps=[],
            error="workflow unavailable",
            isolated=True,
        )

        with self.assertRaisesRegex(RuntimeError, "workflow unavailable"):
            self.sut.check(
                content="struct NewFeature {}",
                path="/project/Sources/NewFeature.swift",
                language="Swift",
                parent_session_id="parent-session",
            )

        self.runner.run.assert_not_called()
        self.runner_factory.make.assert_not_called()
