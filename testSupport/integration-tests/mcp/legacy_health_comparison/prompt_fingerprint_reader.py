"""Fingerprints the exact executed legacy review prompt."""

from collections.abc import Callable
from pathlib import Path

from harness.storage.content_hashing import ContentHashing

"""
solid-name: LegacyPromptFingerprintReader
solid-category: utility
solid-spec: [SPEC-077]
solid-description: Derives the fingerprint of the executed legacy review prompt.
"""


class LegacyPromptFingerprintReader:
    def __init__(self, prompt: Callable[[Path], str], hasher: ContentHashing) -> None:
        self._prompt = prompt
        self._hasher = hasher

    def read(self, transcript: Path) -> tuple[str, str]:
        prompt = self._prompt(transcript)
        return prompt, self._hasher.hash(prompt.encode("utf-8"))
