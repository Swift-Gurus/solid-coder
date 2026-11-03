"""Constructs executed review prompt fingerprinting from shared readers."""

from collections.abc import Callable
from functools import partial
from pathlib import Path

from harness.storage.sha256_content_hasher import Sha256ContentHasher
from legacy_health_comparison.prompt_fingerprint_reader import (
    LegacyPromptFingerprintReader,
)
from utils.prompt_builder import PlainTextFileReader

from testSupport.harness.codex.transcript.codex_review_prompt_reader import (
    CodexReviewPromptReader,
)
from testSupport.harness.codex.transcript.codex_transcript_prompt_event import (
    CodexTranscriptPromptEvent,
)
from testSupport.harness.codex_protocol.line_decoder import CodexTranscriptLineDecoder

"""
solid-name: LegacyPromptFingerprintReaderFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Creates executed legacy review prompt fingerprint readers.
"""


class LegacyPromptFingerprintReaderFactory:
    def make(self) -> Callable[[Path], tuple[str, str]]:
        reader = CodexReviewPromptReader(
            PlainTextFileReader(),
            CodexTranscriptLineDecoder(
                CodexTranscriptPromptEvent.model_validate_json
            ).decode,
        )
        return LegacyPromptFingerprintReader(
            partial(reader.read, prompt_marker="You are a SOLID code quality gate"),
            Sha256ContentHasher(),
        ).read
