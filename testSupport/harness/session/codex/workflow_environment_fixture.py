"""Captures workflow child context through the shared offline lifecycle fixture."""

from collections.abc import Callable

import pytest

from testSupport.harness.session.codex.fixture import CodexSessionFixture

"""
solid-name: capture_workflow_environment
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Captures the child workflow environment through the isolated session lifecycle for stop-gate integration checks.
"""


@pytest.fixture(name="workflow_child_environment")
def capture_workflow_environment() -> Callable[[], dict[str, str]]:
    def capture() -> dict[str, str]:
        case = CodexSessionFixture()
        try:
            case.setUp()
            case.output.run(
                '{"type":"thread.started","thread_id":"workflow-child"}\n', "completed"
            )
            return case.execute.call_args.args[1]
        finally:
            case.doCleanups()

    return capture
