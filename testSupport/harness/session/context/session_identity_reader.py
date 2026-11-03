"""Reads the launching session independently of the selected child backend."""

from collections.abc import Mapping

from testSupport.harness.session.context.parent_session_reading import (
    ParentSessionReading,
)

"""
solid-name: SessionIdentityReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Resolves the launching session from the current live-test context.
"""


class SessionIdentityReader(ParentSessionReading):
    def __init__(self, environment: Mapping[str, str]) -> None:
        self._environment = environment

    def identity(self) -> str:
        claude_session_id = self._environment.get("CLAUDE_CODE_SESSION_ID", "")
        if claude_session_id:
            return claude_session_id
        codex_thread_id = self._environment.get("CODEX_THREAD_ID", "")
        if codex_thread_id:
            return codex_thread_id
        raise RuntimeError(
            "Live tests require CLAUDE_CODE_SESSION_ID or CODEX_THREAD_ID"
        )
