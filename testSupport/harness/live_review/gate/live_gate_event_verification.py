from collections.abc import Callable
from pathlib import Path

from review.normalized_review_input import NormalizedReviewInput
from source.analysis.provenance.resolved_type_inspections import ResolvedTypeInspections

from testSupport.harness.evidence.live_gate_event import LiveGateEvent

"""
solid-name: LiveGateEventVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies live gate execution evidence.
"""


class LiveGateEventVerification:
    def __init__(self, case, read_events: Callable[[Path], list[dict]]) -> None:
        self._case = case
        self._read_events = read_events

    def verify(self, events: list[LiveGateEvent]) -> None:
        case = self._case
        case.assertions.assertEqual(events[-1].event, "run_completed")
        case.assertions.assertNotIn("run_failed", {event.event for event in events})
        self._verify_preparation(events)
        child_sessions = {
            event.session_id
            for event in events
            if event.event == "session_step_recorded" and event.session_id != "engine"
        }
        case.assertions.assertEqual(len(child_sessions), 1)
        case.assertions.assertNotIn(case.assertions.parent_session_id, child_sessions)
        case.assertions.assertNotIn("", child_sessions)
        submitted_this_turn = 0
        largest_submission = 0
        for event in events:
            if event.event == "turn_counted":
                submitted_this_turn = 0
            if event.event == "step_completed" and event.session_id in child_sessions:
                submitted_this_turn += 1
                largest_submission = max(largest_submission, submitted_this_turn)
        case.assertions.assertGreater(
            largest_submission, 1, "No combined model submission was accepted"
        )
        self._verify_inspections(events)

    def verify_parallel(self, owner: Path, children: list[Path]) -> None:
        case = self._case
        parent = self._read_events(owner / "events.jsonl")
        case.assertions.assertEqual(parent[-1]["event"], "run_completed")
        self._verify_preparation(
            [LiveGateEvent.model_validate(event) for event in parent]
        )
        admitted = [
            event for event in parent if event["event"] == "delegation_admitted"
        ]
        accepted = [
            event for event in parent if event["event"] == "delegation_accepted"
        ]
        case.assertions.assertEqual(
            {event["worker_mode"] for event in admitted + accepted},
            {case.PARALLEL_DELEGATE},
        )
        case.assertions.assertEqual(
            {event["assignment_id"] for event in admitted},
            {event["assignment_id"] for event in accepted},
        )
        case.assertions.assertGreater(len(accepted), 1)
        delegated_events = []
        for location in children:
            child = self._read_events(location / "events.jsonl")
            case.assertions.assertEqual(child[-1]["event"], "run_completed")
            delegated_events.extend(
                LiveGateEvent.model_validate(event) for event in child
            )
        self._verify_inspections(delegated_events)

    def _verify_preparation(self, events: list[LiveGateEvent]) -> None:
        case = self._case
        prepared = [
            event
            for event in events
            if event.event == "step_completed"
            and (event.local_step_id or event.step_id) == "prepare_review"
        ]
        case.assertions.assertEqual(len(prepared), 1)
        case.assertions.assertEqual(prepared[0].session_id, "engine")
        normalized = NormalizedReviewInput.model_validate(prepared[0].outputs)
        case.assertions.assertEqual(normalized.review_file.target.code, case.content)
        case.assertions.assertEqual(
            [unit.target.name for unit in normalized.units],
            case.EXPECTED_UNIT_NAMES,
        )
        case.assertions.assertEqual(
            normalized.source_context.sources[0].path.resolve(),
            case.project.review_target.resolve(),
        )

    def _verify_inspections(self, events: list[LiveGateEvent]) -> None:
        case = self._case
        inspected = [
            ResolvedTypeInspections.model_validate(event.outputs)
            for event in events
            if event.event == "step_completed"
            and (event.local_step_id or event.step_id) == "prepare_type_inspections"
        ]
        case.assertions.assertTrue(
            inspected, "The gate did not run semantic type-inspection preparation"
        )
        for prepared_inspections in inspected:
            case.assertions.assertEqual(prepared_inspections.limitations, [])
