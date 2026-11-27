"""Verifies one prospective workflow review contract."""

from importlib import import_module

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture

from harness.flow.flow_status_result import FlowStatusResult

"""
solid-name: TestWorkflowPropagatesChildRunnerErrorWithRetryAction
solid-category: unit-test
solid-description: Verifies prospective review coordination.
"""


class TestWorkflowPropagatesChildRunnerErrorWithRetryAction(
    WorkflowHealthCheckerFixture
):
    __test__ = True

    def test_propagates_child_runner_error_with_retry_action(self) -> None:
        self.runner.run.side_effect = RuntimeError(
            "Script failed: SyntaxError: Unexpected string"
        )
        self.flow.flow_status.return_value = FlowStatusResult(
            flow="SOLID Gate on Write",
            run_id="gate-run",
            status="ready",
            turn_count=1,
            max_turns=500,
            completed=[],
            running=[],
            pending=["rule.metric"],
        )

        with self.assertRaises(RuntimeError) as raised:
            self.sut.check(
                content="struct NewFeature {}",
                path="/project/Sources/NewFeature.swift",
                language="Swift",
                parent_session_id="parent-session",
            )

        message = str(raised.exception)
        self.assertIn("Gate workflow did not complete: ready", message)
        self.assertIn("SyntaxError: Unexpected string", message)
        self.assertIn("Pending workflow steps: rule.metric", message)
        self.assertIn("Retry the same write", message)
        self.assertIn("new isolated review", message)
        self.flow.flow_status.assert_called_once_with("gate-run")
