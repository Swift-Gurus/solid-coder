"""Contract for reading client-reported workflow failures."""

from typing import Protocol

"""
solid-name: CodexFlowFailureReading
solid-category: abstraction
solid-description: Reads the current workflow tool failure from Codex session evidence.
"""


class CodexFlowFailureReading(Protocol):
    def has_failure(self, path: str, run_id: str) -> bool: ...
