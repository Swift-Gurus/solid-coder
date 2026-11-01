import hashlib
import json

from testSupport.harness.evidence.hook_permission_evidence import HookPermissionEvidence
from testSupport.harness.evidence.live_gate_event import LiveGateEvent
from testSupport.harness.live_review.gate.live_gate_events_verifying import (
    LiveGateEventsVerifying,
)
from testSupport.harness.live_review.gate.live_gate_findings_verifying import (
    LiveGateFindingsVerifying,
)
from testSupport.harness.live_review.gate.live_gate_protocol_verifying import (
    LiveGateProtocolVerifying,
)

"""
solid-name: LiveGateOutcomeVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies live pre-write permission outcomes.
"""


class LiveGateOutcomeVerification:
    def __init__(
        self,
        case,
        events: LiveGateEventsVerifying,
        results: LiveGateFindingsVerifying,
        routing: LiveGateProtocolVerifying,
    ) -> None:
        self._case = case
        self._events = events
        self._results = results
        self._routing = routing

    def verify(self, completed) -> None:
        case = self._case
        case.assertions.assertEqual(
            completed.returncode, 0, f"Inspect {case.artifacts}"
        )
        raw_response = (case.artifacts / "hook-stdout.json").read_text().strip()
        response = (
            HookPermissionEvidence.model_validate_json(raw_response)
            if raw_response
            else None
        )
        reason = response.reason if response else ""
        case.assertions.assertEqual(
            response.decision if response else "allow", case.EXPECTED_DECISION, reason
        )
        case.assertions.assertNotIn("Gate subprocess failed", reason, reason)
        if case.EXPECTED_DECISION == "deny":
            case.assertions.assertIn("SEVERE violation(s) found", reason, reason)
        case.assertions.assertFalse(case.project.review_target.exists())
        case.assertions.assertFalse((case.project.root / "runs").exists())

        gate_log = (case.audit / "gate.log").read_text()
        case.assertions.assertIn(
            f"health_check_mode={case.HEALTH_CHECK_MODE} backend={case.llm.backend} model={case.llm.model}",
            gate_log,
        )
        other_mode = "legacy" if case.HEALTH_CHECK_MODE == "workflow" else "workflow"
        case.assertions.assertNotIn(f"health_check_mode={other_mode}", gate_log)
        case.assertions.assertIn(
            f"source_sha256={hashlib.sha256(case.content.encode()).hexdigest()}",
            gate_log,
        )
        self._routing.verify()
        if case.HEALTH_CHECK_MODE == "legacy":
            self._results.verify_legacy()
            return
        case.assertions.assertIn("gate_review_outcome run_id=", gate_log)
        event_paths = list((case.audit / "runs" / "subagents").glob("*/events.jsonl"))
        case.assertions.assertEqual(
            len(event_paths), 1, f"Unexpected gate runs: {event_paths}"
        )
        events_path = event_paths[0]
        metadata = json.loads((events_path.parent / "run-metadata.json").read_text())
        case.assertions.assertEqual(
            metadata["submission_format"], case.SUBMISSION_FORMAT
        )
        if case.SUBMISSION_FORMAT == "flat_array":
            case.assertions.assertTrue(metadata["submission_targets"])
        case.assertions.assertEqual(
            events_path.read_bytes(),
            (
                case.artifacts / "audit" / events_path.relative_to(case.audit)
            ).read_bytes(),
        )
        events = [
            LiveGateEvent.model_validate_json(line)
            for line in events_path.read_text().splitlines()
            if line.strip()
        ]
        self._events.verify(events)
        self._results.verify(events_path.parent, reason)
