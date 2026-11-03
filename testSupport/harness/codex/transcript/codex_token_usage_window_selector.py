"""Selects cumulative usage within a typed transcript interval."""

from datetime import datetime

from testSupport.harness.codex.transcript.codex_token_usage import CodexTokenUsage
from testSupport.harness.codex.transcript.codex_transcript_timestamped_token_event import (
    CodexTranscriptTimestampedTokenEvent,
)

"""
solid-name: CodexTokenUsageWindowSelector
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Selects the last recorded cumulative usage within a review time window.
"""


class CodexTokenUsageWindowSelector:
    def select(
        self,
        events: list[CodexTranscriptTimestampedTokenEvent],
        started_at: datetime | None,
        completed_at: datetime,
    ) -> CodexTokenUsage:
        return next(
            (
                event.token_usage
                for event in reversed(events)
                if (started_at is None or started_at <= event.timestamp)
                and event.timestamp <= completed_at
            ),
            CodexTokenUsage.unavailable(),
        )
