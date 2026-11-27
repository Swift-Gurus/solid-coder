"""Constructs stop-hook enforcement assertions from shared readers."""

import unittest
from collections.abc import Callable
from pathlib import Path

from harness.run.event_replayer import EventParser
from harness.serialization.json_loading import JsonLoader
from production_child.session_binding_assertions import StopSessionBindingAssertions
from serialization.json_serializer import JsonSerializer
from transition_enforcement.denial_assertions import StopHookDenialAssertions
from transition_enforcement.event_assertions import StopGateEventAssertions
from transition_enforcement.summary_formatter import StopSessionSummaryFormatter

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex_protocol.line_decoder import CodexTranscriptLineDecoder
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.harness.workflow.preserved_live_workflow_run import (
    PreservedLiveWorkflowRun,
)

"""
solid-name: StopGateAssertionFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates stop-time enforcement checks and optional denial transcript verification.
"""


class StopGateAssertionFactory:
    def make(
        self,
        assertions: unittest.TestCase,
        verify_denial: bool,
        run_id: str | None = None,
    ) -> Callable[[PreservedLiveWorkflowRun], None]:
        extra = (
            StopHookDenialAssertions(
                assertions,
                Path.read_text,
                CodexTranscriptLineDecoder(
                    CodexTranscriptPromptEvent.model_validate_json
                ).decode,
                verify_binding=(
                    StopSessionBindingAssertions(
                        assertions,
                        run_id,
                        CodexTranscriptLineDecoder(
                            CodexToolCallEvent.model_validate_json
                        ).decode,
                        JsonLoader(),
                    ).verify
                    if run_id is not None
                    else None
                ),
            ).verify
            if verify_denial
            else None
        )
        return StopGateEventAssertions(
            assertions,
            FlowRunEventReader(EventParser()).read,
            StopSessionSummaryFormatter(JsonLoader(), JsonSerializer()).format,
            extra,
            require_denial_order=verify_denial,
        ).verify
