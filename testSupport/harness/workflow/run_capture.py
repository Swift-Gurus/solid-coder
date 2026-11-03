"""Selects and captures the canonical run produced by a workflow session."""

import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Generic, TypeVar

from testSupport.harness.session.live_session_result import LiveSessionResult

Captured = TypeVar("Captured")
"""
solid-name: LiveWorkflowRunCapture
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Captures the new canonical workflow run and verifies its preserved result.
"""


class LiveWorkflowRunCapture(Generic[Captured]):
    def __init__(
        self,
        runs_directory: Path,
        assertions: unittest.TestCase,
        preserve: Callable[[Path, LiveSessionResult], Captured],
        verify_ownership: Callable[[LiveSessionResult, Captured], None],
    ) -> None:
        self._runs_directory = runs_directory
        self._assertions = assertions
        self._preserve = preserve
        self._verify_ownership = verify_ownership

    def capture(self, session: LiveSessionResult, before: set[Path]) -> Captured:
        after = (
            set(self._runs_directory.glob("*/events.jsonl"))
            if self._runs_directory.exists()
            else set()
        )
        new_event_logs = after - before
        self._assertions.assertTrue(
            new_event_logs,
            f"No flow event log was created. Session output: {session.final_output}",
        )
        events_path = max(new_event_logs, key=lambda path: path.stat().st_mtime)
        preserved = self._preserve(events_path, session)
        self._verify_ownership(session, preserved)
        return preserved
