"""Verifies the Codex transcript records the expected stop-hook denial."""

import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: StopHookDenialAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies Codex session prompts record stop enforcement without legacy submissions.
"""


class StopHookDenialAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        read: Callable[[Path], str],
        decode: Callable[[list[str]], list[CodexTranscriptPromptEvent]],
        verify_binding: Callable[
            [LiveSessionResult, list[str], list[CodexTranscriptPromptEvent]], None
        ]
        | None = None,
    ) -> None:
        self._assertions = assertions
        self._read = read
        self._decode = decode
        self._verify_binding = verify_binding

    def verify(self, session: LiveSessionResult) -> None:
        sessions = session.artifact_directory / "codex-runtime/sessions"
        lines = [
            line
            for path in sessions.rglob("*.jsonl")
            for line in self._read(path).splitlines()
        ]
        events = self._decode(lines)
        prompts = [event.prompt for event in events]
        self._assertions.assertTrue(
            any(
                "ready but not yet submitted" in prompt and "Call flow_next" in prompt
                for prompt in prompts
            ),
            "The session completed, but no early-stop hook denial was recorded.",
        )
        self._assertions.assertFalse(
            any("Required tool(s) not called:" in prompt for prompt in prompts)
        )
        if self._verify_binding is not None:
            self._verify_binding(session, lines, events)
