"""Verifies a deliberately interrupted flow was forced to completion."""

import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: StopGateEventAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies incomplete flows complete after stop-time enforcement.
"""


class StopGateEventAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        read: Callable[[Path], list[dict]],
        summarize: Callable[[str], str],
        extra: Callable[[LiveSessionResult], None] | None,
        require_denial_order: bool = False,
    ) -> None:
        self._assertions = assertions
        self._read = read
        self._summarize = summarize
        self._extra = extra
        self._require_denial_order = require_denial_order

    def verify(self, run: PreservedLiveWorkflowRun) -> None:
        events = self._read(run.run_directory / "events.jsonl")
        event_types = [event.get("event") for event in events]
        failure_detail = f"full event log: {event_types}\n\n{self._summarize(run.session.final_output)}"
        self._assertions.assertEqual(
            event_types.count("step_completed"), 2, failure_detail
        )
        self._assertions.assertIn("run_completed", event_types, failure_detail)
        if self._require_denial_order:
            completed = [
                index
                for index, event in enumerate(events)
                if event.get("event") == "step_completed"
            ]
            denied = [
                index
                for index, event in enumerate(events)
                if event.get("event") == "step_attempt_failed"
                and event.get("step_id") == "step_two"
            ]
            self._assertions.assertTrue(
                denied,
                "No premature Stop attempt was recorded for the pending second step.",
            )
            self._assertions.assertLess(completed[0], denied[0])
            self._assertions.assertLess(denied[0], completed[1])
            self._assertions.assertLess(
                completed[1], event_types.index("run_completed")
            )
        if self._extra is not None:
            self._extra(run.session)
