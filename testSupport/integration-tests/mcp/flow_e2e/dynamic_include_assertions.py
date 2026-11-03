"""Verifies dynamic workflow fan-out and child outcomes."""

import unittest
from collections.abc import Callable
from pathlib import Path

"""
solid-name: FlowDynamicIncludeAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies dynamic workflow fan-out and persisted child outcomes.
"""


class FlowDynamicIncludeAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        execute: Callable[[Path, list[str]], list[dict]],
        workflow: Path,
    ) -> None:
        self._assertions = assertions
        self._execute = execute
        self._workflow = workflow

    def verify(self) -> None:
        events = self._execute(
            self._workflow,
            prohibited_prompt_fragments=[
                "Alpha inspected",
                "Beta inspected",
                "DYNAMIC WORKFLOW COMPLETE",
            ],
        )
        completed = [
            event for event in events if event.get("event") == "step_completed"
        ]
        completed_step_ids = [event.get("step_id") for event in completed]
        self._assertions.assertEqual(
            completed_step_ids,
            [
                "prepare_units",
                "review-1.inspect",
                "review-2.inspect",
                "review-1.report",
                "review-2.report",
                "summarize",
            ],
        )
        included_events = [
            event
            for event in completed
            if str(event.get("step_id", "")).startswith("review-")
        ]
        self._assertions.assertEqual(
            [event.get("workflow_source_index") for event in included_events],
            [0, 1, 0, 1],
        )
        self._assertions.assertEqual(
            [event.get("workflow_instance_id") for event in included_events],
            ["review-1", "review-2", "review-1", "review-2"],
        )
        self._assertions.assertEqual(
            [event.get("local_step_id") for event in included_events],
            ["inspect", "inspect", "report", "report"],
        )
        self._assertions.assertEqual(
            [event.get("item") for event in included_events],
            [
                {"name": "Alpha"},
                {"name": "Beta"},
                {"name": "Alpha"},
                {"name": "Beta"},
            ],
        )
        self._assertions.assertEqual(
            [event.get("outputs") for event in included_events],
            [
                {"finding": "Alpha inspected"},
                {"finding": "Beta inspected"},
                {"report": "Alpha reported"},
                {"report": "Beta reported"},
            ],
        )
        self._assertions.assertEqual(
            completed[-1].get("outputs"),
            {"sentence": "DYNAMIC WORKFLOW COMPLETE"},
        )
        event_types = [event.get("event") for event in events]
        self._assertions.assertEqual(event_types[0], "run_started")
        self._assertions.assertEqual(event_types[-1], "run_completed")
        self._assertions.assertFalse(
            {"step_attempt_failed", "step_rejected", "run_failed"}.intersection(
                event_types
            ),
            event_types,
        )
