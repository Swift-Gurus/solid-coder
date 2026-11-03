"""Reads validated child-session results from process output."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.codex.process_event import CodexProcessEvent
from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: CodexSessionResultReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Validates child identity and final output before returning an integration-session result.
"""


class CodexSessionResultReader:
    def __init__(self, decode: Callable[[str], CodexProcessEvent]) -> None:
        self._decode = decode

    def read(
        self, event_stream: str, result_path: Path, artifacts: Path
    ) -> LiveSessionResult:
        if not result_path.exists():
            raise RuntimeError("Codex session returned no final output")
        for line in event_stream.splitlines():
            event = self._decode(line)
            if event.event_type == "thread.started" and event.thread_id:
                return LiveSessionResult(
                    session_id=event.thread_id,
                    final_output=result_path.read_text(encoding="utf-8"),
                    artifact_directory=artifacts,
                )
        raise RuntimeError("Codex session returned no child thread ID")
