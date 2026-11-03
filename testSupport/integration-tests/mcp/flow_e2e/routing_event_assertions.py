"""Verifies routing decisions and delegated unit branch evidence."""

import unittest
from collections.abc import Callable, Sequence

from flow_e2e.classification_case import ClassificationCase

"""
solid-name: FlowRoutingEventAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies routing decisions and delegated unit branch evidence.
"""


class FlowRoutingEventAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        matching: Callable[[list[dict], str, str], list[dict]],
        expected_prefix: Sequence[str],
    ) -> None:
        self._assertions = assertions
        self._matching_step_events = matching
        self._expected_prefix = expected_prefix

    def verify(self, events: list[dict], case: ClassificationCase) -> None:
        event_types = [event.get("event") for event in events]
        completed_sequence = [
            event.get("step_id", event.get("instance_id"))
            for event in events
            if event.get("event") == "step_completed"
        ]
        classification_event = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event.get("step_id") == "classify"
        )
        completed_branch_event = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event.get("step_id") == case.completed_branch
        )
        skipped_branch_events = [
            event
            for event in events
            if event.get("event") == "step_skipped"
            and event.get("step_id") == case.skipped_branch
        ]
        delegated_sessions = self._matching_step_events(
            events,
            event_type="step_completed",
            step_id="delegate",
        )
        completed_prefix = [
            *self._expected_prefix,
            "classify",
            case.completed_branch,
        ]
        question_unit_completed = self._matching_step_events(
            events,
            event_type="step_completed",
            step_id="handle_question_units",
        )
        question_unit_skipped = self._matching_step_events(
            events,
            event_type="step_skipped",
            step_id="handle_question_units",
        )
        statement_unit_completed = self._matching_step_events(
            events,
            event_type="step_completed",
            step_id="handle_statement_units",
        )
        statement_unit_skipped = self._matching_step_events(
            events,
            event_type="step_skipped",
            step_id="handle_statement_units",
        )
        self._assertions.assertEqual(event_types[0], "run_started", event_types)
        self._assertions.assertEqual(
            completed_sequence[: len(completed_prefix)], completed_prefix
        )
        self._assertions.assertEqual(completed_sequence[-1], "summarize", event_types)
        self._assertions.assertEqual(
            completed_sequence.count("prepare_units"), 1, event_types
        )
        self._assertions.assertEqual(len(delegated_sessions), 2, event_types)
        ordered_delegated_sessions = sorted(
            delegated_sessions,
            key=lambda event: event["iteration_index"],
        )
        self._assertions.assertEqual(
            [event["iteration_index"] for event in ordered_delegated_sessions],
            [0, 1],
        )
        self._assertions.assertEqual(
            [event["outputs"]["child_value"] for event in ordered_delegated_sessions],
            [42, 42],
        )
        self._assertions.assertEqual(
            {event["session_id"] for event in delegated_sessions},
            {"engine"},
        )
        self._assertions.assertEqual(
            classification_event["outputs"]["category"],
            case.expected_category,
        )
        self._assertions.assertEqual(
            completed_branch_event["outputs"]["sentence"],
            case.expected_sentence,
        )
        self._assertions.assertEqual(len(skipped_branch_events), 1, event_types)
        self._assert_unit_route(
            completed=question_unit_completed,
            skipped=question_unit_skipped,
            completed_index=0,
            skipped_index=1,
            expected_sentence="QUESTION UNIT SELECTED",
        )
        self._assert_unit_route(
            completed=statement_unit_completed,
            skipped=statement_unit_skipped,
            completed_index=1,
            skipped_index=0,
            expected_sentence="STATEMENT UNIT SELECTED",
        )
        self._assertions.assertFalse(
            {"step_attempt_failed", "step_rejected", "run_failed"}.intersection(
                event_types
            ),
            event_types,
        )
        self._assertions.assertEqual(event_types[-1], "run_completed", event_types)

    def _assert_unit_route(
        self,
        completed: list[dict],
        skipped: list[dict],
        completed_index: int,
        skipped_index: int,
        expected_sentence: str,
    ) -> None:
        self._assertions.assertEqual(len(completed), 1)
        self._assertions.assertEqual(len(skipped), 1)
        self._assertions.assertEqual(completed[0]["iteration_index"], completed_index)
        self._assertions.assertEqual(skipped[0]["iteration_index"], skipped_index)
        self._assertions.assertEqual(
            completed[0]["outputs"]["sentence"], expected_sentence
        )
        self._assertions.assertEqual(skipped[0]["evidence"]["kind"], "comparison")
        self._assertions.assertFalse(skipped[0]["evidence"]["matched"])
        self._assertions.assertTrue(skipped[0]["evidence"]["actual"]["present"])
