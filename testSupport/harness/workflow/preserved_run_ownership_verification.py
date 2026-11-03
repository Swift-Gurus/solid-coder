"""Coordinates preserved event loading and child-session verification."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: PreservedRunOwnershipVerification
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies child-session ownership of a preserved workflow run.
"""


class PreservedRunOwnershipVerification:
    def __init__(
        self,
        read: Callable[[Path], list[dict]],
        verify: Callable[[LiveSessionResult, list[dict]], None],
    ) -> None:
        self._read = read
        self._verify = verify

    def verify(self, session: LiveSessionResult, run: PreservedLiveWorkflowRun) -> None:
        self._verify(session, self._read(run.run_directory / "events.jsonl"))
