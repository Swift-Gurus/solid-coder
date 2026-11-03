"""Verifies flow ownership in active pointers or completed runs."""

import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: FlowScopingOwnershipAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies flow run ownership belongs to the spawned session.
"""


class FlowScopingOwnershipAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        runs: Path,
        read: Callable[[Path], list[dict]],
    ) -> None:
        self._assertions = assertions
        self._runs = runs
        self._read = read

    def verify(self, session: LiveSessionResult, before: set[Path]) -> None:
        expected_pointer = self._runs / f"active-{session.session_id}.json"
        self._assertions.assertFalse((self._runs / "active.json").exists())
        if expected_pointer.exists():
            return
        new_event_logs = set(self._runs.glob("*/events.jsonl")) - before
        child_owned_logs = [self._read(path) for path in new_event_logs]
        child_owned_logs = [
            events
            for events in child_owned_logs
            if any(event.get("session_id") == session.session_id for event in events)
        ]
        self._assertions.assertEqual(
            len(child_owned_logs),
            1,
            "No active pointer or completed run events matched the child session ID. "
            f"Child: {session.session_id}; output: {session.final_output}",
        )
        self._assertions.assertIn(
            "run_completed", [event.get("event") for event in child_owned_logs[0]]
        )
