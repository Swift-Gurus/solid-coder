"""Verifies one prospective workflow review contract."""

from importlib import import_module
from unittest.mock import MagicMock

WorkflowHealthCheckerFixture = import_module(
    "testSupport.mcp-server.hooks.workflow_health_checker_fixture"
).WorkflowHealthCheckerFixture


"""
solid-name: TestWorkflowOriginalSourceVerificationPrecedesTheChildSession
solid-category: unit-test
solid-description: Verifies prospective review coordination.
"""


class TestWorkflowOriginalSourceVerificationPrecedesTheChildSession(
    WorkflowHealthCheckerFixture
):
    __test__ = True

    def test_original_source_verification_precedes_the_child_session(self) -> None:
        calls = MagicMock()
        calls.attach_mock(self.introductions.execute, "verify")
        calls.attach_mock(self.runner.run, "run")

        self.sut.check(
            "struct NewFeature {}",
            "/project/Sources/NewFeature.swift",
            "Swift",
            "parent",
        )

        self.assertEqual([call[0] for call in calls.mock_calls], ["verify", "run"])
