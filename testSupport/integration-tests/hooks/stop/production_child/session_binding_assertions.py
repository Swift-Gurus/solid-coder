"""Verifies isolated-run identity across Stop feedback and continuation."""

import unittest
from collections.abc import Callable

from harness.serialization.json_loading import JsonLoading

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex_protocol.tool_call_event import CodexToolCallEvent
from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: StopSessionBindingAssertions
solid-category: unit-test
solid-description: Verifies Stop feedback resumes the original child session and isolated workflow.
"""


class StopSessionBindingAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        run_id: str,
        decode_calls: Callable[[list[str]], list[CodexToolCallEvent]],
        loader: JsonLoading,
    ) -> None:
        self._assertions = assertions
        self._run_id = run_id
        self._decode_calls = decode_calls
        self._loader = loader

    def verify(
        self,
        session: LiveSessionResult,
        lines: list[str],
        prompts: list[CodexTranscriptPromptEvent],
    ) -> None:
        paths = list(
            (session.artifact_directory / "codex-runtime/sessions").rglob("*.jsonl")
        )
        self._assertions.assertEqual(
            len(paths), 1, "The review must retain one child session."
        )
        self._assertions.assertIn(session.session_id, paths[0].name)
        feedback = [
            event
            for event in prompts
            if self._run_id in event.prompt
            and "ready but not yet submitted" in event.prompt
        ]
        self._assertions.assertTrue(
            feedback, "No Stop denial for the bound isolated run reached the child."
        )
        calls = self._decode_calls(lines)
        self._assertions.assertGreaterEqual(len(calls), 2)
        for call in calls:
            self._assertions.assertTrue(
                call.invokes("flow_next") and call.name != "exec",
                f"Unexpected child tool: {call.name}",
            )
            self._assertions.assertEqual(
                self._loader.safe_load(call.input).get("run_id"), self._run_id
            )
        self._assertions.assertTrue(
            any(call.timestamp < feedback[0].timestamp for call in calls)
        )
        self._assertions.assertTrue(
            any(call.timestamp > feedback[0].timestamp for call in calls),
            "The child did not continue after Stop denial.",
        )
