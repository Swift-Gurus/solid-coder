"""Verifies co-located metric derivation and submission ordering."""

import unittest
from collections.abc import Callable
from pathlib import Path

"""
solid-name: CoLocatedMetricAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies co-located metric outputs, derivation and submission ordering.
"""


class CoLocatedMetricAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        execute: Callable[[Path], list[dict]],
        fixture: Path,
        combined_fixture: Path,
    ) -> None:
        self._assertions = assertions
        self._execute = execute
        self._fixture = fixture
        self._combined_fixture = combined_fixture

    def verify_simple(self) -> None:
        events = self._execute(self._fixture)
        completed = [
            event for event in events if event.get("event") == "step_completed"
        ]
        completed_by_step = {event["step_id"]: event for event in completed}
        self._assertions.assertEqual(
            [event["step_id"] for event in completed],
            [
                "classify_actions",
                "action_count",
                "total_count",
                "classify_exception",
            ],
        )
        self._assertions.assertEqual(
            completed_by_step["action_count"]["outputs"]["value"], 2
        )
        self._assertions.assertEqual(
            completed_by_step["total_count"]["outputs"]["value"], 3
        )
        self._assertions.assertEqual(
            completed_by_step["action_count"]["metric_derivation"]["matched_indexes"],
            [1, 2],
        )
        self._assertions.assertEqual(
            completed_by_step["total_count"]["metric_derivation"]["matched_indexes"],
            [0, 1, 2],
        )
        self._assertions.assertEqual(
            len([event for event in completed if event.get("session_id") != "engine"]),
            2,
        )
        self._assertions.assertFalse(
            {
                "step_attempt_failed",
                "step_rejected",
                "run_failed",
            }.intersection(event.get("event") for event in events),
            events,
        )
        self._assertions.assertEqual(events[-1].get("event"), "run_completed")

    def verify_combined(self) -> None:
        events = self._execute(self._combined_fixture)
        completed = [
            event for event in events if event.get("event") == "step_completed"
        ]
        self._assertions.assertEqual(
            [event["step_id"] for event in completed],
            [
                "classify_actions",
                "classify_variable_usage",
                "classify_stakeholders",
                "action_count",
                "cohesion_groups",
                "stakeholder_count",
                "classify_exception",
            ],
        )
        metrics = [event for event in completed if event.get("session_id") == "engine"]
        self._assertions.assertEqual(
            [event["step_id"] for event in metrics],
            ["action_count", "cohesion_groups", "stakeholder_count"],
        )
        self._assertions.assertEqual(
            [event["outputs"]["value"] for event in metrics], [2, 2, 2]
        )
        self._assertions.assertEqual(
            metrics[0]["metric_derivation"]["matched_indexes"], [1, 2]
        )
        self._assertions.assertEqual(
            metrics[1]["metric_derivation"]["component_evidence"]["components"],
            [[0, 1], [2]],
        )
        scored = [event for event in events if event.get("event") == "metric_scored"]
        self._assertions.assertEqual(
            [event["metric_id"] for event in scored],
            ["ACTIONS", "GROUPS", "STAKEHOLDERS"],
        )
        self._assertions.assertEqual([event["value"] for event in scored], [2, 2, 2])
        self._assertions.assertEqual(
            [event["severity"] for event in scored], ["SEVERE"] * 3
        )
        self._assertions.assertEqual(
            [
                event["total"]
                for event in events
                if event.get("event") == "turn_counted"
            ],
            [1, 2],
            "One combined classification submission, then one dependent exception submission.",
        )
        self._assertions.assertFalse(
            {"step_attempt_failed", "step_rejected", "run_failed"}.intersection(
                event.get("event") for event in events
            ),
            events,
        )
        self._assertions.assertEqual(events[-1].get("event"), "run_completed")
