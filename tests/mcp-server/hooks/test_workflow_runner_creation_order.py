"""Verifies child construction follows successful workflow startup."""

from importlib import import_module
from unittest.mock import MagicMock

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture


"""
solid-name: TestWorkflowRunnerCreationOrder
solid-category: unit-test
solid-description: Verifies review children are constructed after workflow startup supplies their run identity.
"""


class TestWorkflowRunnerCreationOrder(WorkflowHealthCheckerFixture):
    __test__ = True

    def test_run_identity_is_bound_after_startup(self):
        self.runner_factory.make.assert_not_called()
        calls = MagicMock()
        calls.attach_mock(self.flow.flow_start, "start")
        calls.attach_mock(self.runner_factory.make, "make")
        calls.attach_mock(self.runner.run, "run")

        self.sut.check("struct Example {}", "/project/Example.swift", "Swift", "parent")

        self.assertEqual(
            [call[0] for call in calls.mock_calls], ["start", "make", "run"]
        )
        self.runner_factory.make.assert_called_once_with("gate-run")
