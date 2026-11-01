"""Verifies preserved workflow calls and source delivery."""

from collections.abc import Callable
from pathlib import Path

from harness.run.event_replayer import EventParser

from testSupport.harness.codex_protocol.evidence import CodexProtocolEvidence
from testSupport.harness.evidence.live_gate_event import LiveGateEvent
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: LiveWorkflowProtocolVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies successful live workflow protocol completion, source delivery and preserved session ownership evidence.
"""


class LiveWorkflowProtocolVerification:
    def __init__(self, context, read: Callable[[Path], CodexProtocolEvidence]) -> None:
        self._context = context
        self._read = read

    def verify(self, run: PreservedLiveWorkflowRun) -> None:
        context = self._context
        if context.llm.backend != "codex":
            return
        case = context.assertions
        transcripts = sorted(
            (run.session.artifact_directory / "codex-runtime/sessions").rglob("*.jsonl")
        )
        case.assertEqual(len(transcripts), 1, "Expected one preserved Codex transcript")
        evidence = self._read(transcripts[0])
        evidence_path = run.session.artifact_directory / "codex-protocol-evidence.json"
        evidence_path.write_text(evidence.model_dump_json(indent=2), encoding="utf-8")
        events_path = run.run_directory / "events.jsonl"
        events = (
            [
                LiveGateEvent.model_validate(event)
                for event in EventParser().parse(events_path.read_text().splitlines())
            ]
            if events_path.exists()
            else []
        )
        sessions = {
            event.session_id
            for event in events
            if event.event == "session_step_recorded" and event.session_id != "engine"
        }
        server_confirmed = (
            bool(events)
            and events[0].event == "run_started"
            and events[-1].event == "run_completed"
            and sessions == {run.session.session_id}
            and not evidence.unanswered_call_ids
        )
        case.assertTrue(
            evidence.successful_flow_start_call_ids
            or (server_confirmed and evidence.flow_start_attempts > 0),
            "Expected a successful flow_start MCP response",
        )
        case.assertTrue(
            evidence.successful_flow_next_call_ids
            or (server_confirmed and evidence.flow_next_attempts > 0),
            "Expected a successful flow_next MCP response",
        )
        case.assertFalse(
            evidence.unanswered_call_ids, "Tool calls have no recorded responses"
        )
        source = context.FIXTURE.read_text(encoding="utf-8")
        case.assertEqual("\n".join(evidence.user_prompts).count(source), 1)
        case.assertNotIn(source, "\n".join(evidence.flow_outputs))
        case.assertNotIn(
            "Show the following output to the user exactly as-is",
            transcripts[0].read_text(encoding="utf-8"),
        )
