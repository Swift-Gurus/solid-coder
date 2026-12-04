"""Verifies one prospective workflow review contract."""

from importlib import import_module

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture

from harness.flow.flow_status_result import FlowStatusResult

"""
solid-name: TestWorkflowRejectsNonterminalChildSession
solid-category: unit-test
solid-description: Verifies prospective review coordination.
"""


class TestWorkflowRejectsNonterminalChildSession(WorkflowHealthCheckerFixture):
    __test__ = True

    def test_reports_missing_status_with_the_bound_run_id(self) -> None:
        self.flow.flow_status.return_value = FlowStatusResult(
            flow="",
            run_id="",
            status="no_active_run",
            turn_count=0,
            max_turns=0,
            completed=[],
            running=[],
            pending=[],
        )

        with self.assertRaisesRegex(
            RuntimeError, r"Gate workflow did not complete: no_active_run.*gate-run"
        ) as raised:
            self.sut.check(
                content="struct NewFeature {}",
                path="/project/Sources/NewFeature.swift",
                language="Swift",
                parent_session_id="parent-session",
            )

        self.assertIn(
            "Verify the isolated run and its project context", str(raised.exception)
        )
        self.result_reader.read.assert_not_called()

    def test_rejects_nonterminal_child_session(self) -> None:
        self.runner.run.return_value = (
            "Script failed\nScript error:\nSyntaxError: Unexpected string"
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
        self.result_reader.read.assert_not_called()
