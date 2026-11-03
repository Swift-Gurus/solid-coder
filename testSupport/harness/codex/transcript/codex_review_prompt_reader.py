"""Reads matching review prompts through the typed transcript decoder."""

from collections.abc import Callable
from pathlib import Path

from utils.prompt_builder import TextFileReading

from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)

"""
solid-name: CodexReviewPromptReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Reads the executed review prompt from typed transcript observations.
"""


class CodexReviewPromptReader:
    def __init__(
        self,
        reader: TextFileReading,
        decode: Callable[[list[str]], list[CodexTranscriptPromptEvent]],
    ) -> None:
        self._reader = reader
        self._decode = decode

    def read(self, transcript: Path, prompt_marker: str) -> str:
        content = self._reader.read(transcript)
        if content is None:
            raise RuntimeError(f"Codex transcript is unavailable: {transcript}")
        for event in self._decode(content.splitlines()):
            if prompt_marker in event.prompt:
                return event.prompt
        raise RuntimeError("Codex transcript contains no matching review prompt")
