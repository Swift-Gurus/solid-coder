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
    def __init__(self, case) -> None:
        self._case = case

    def verify(self, events: list[LiveGateEvent]) -> None:
        case = self._case
        case.assertions.assertEqual(events[-1].event, "run_completed")
        case.assertions.assertNotIn("run_failed", {event.event for event in events})
        prepared = [
            event
            for event in events
            if event.event == "step_completed"
            and event.local_step_id == "prepare_review"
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
        inspected = [
            ResolvedTypeInspections.model_validate(event.outputs)
            for event in events
            if event.event == "step_completed"
            and event.local_step_id == "prepare_type_inspections"
        ]
        case.assertions.assertTrue(
            inspected, "The gate did not run semantic type-inspection preparation"
        )
        for prepared_inspections in inspected:
            case.assertions.assertEqual(prepared_inspections.limitations, [])
