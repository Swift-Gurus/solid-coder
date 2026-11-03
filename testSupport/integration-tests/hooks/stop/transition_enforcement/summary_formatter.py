"""Formats child-session output for stop-hook failure diagnostics."""

from harness.serialization.json_loading import JsonLoading
from serialization.json_serializer import JsonSerializing

"""
solid-name: StopSessionSummaryFormatter
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Formats child-session output for enforcement failure diagnostics.
"""


class StopSessionSummaryFormatter:
    def __init__(self, loader: JsonLoading, serializer: JsonSerializing) -> None:
        self._loader = loader
        self._serializer = serializer

    def format(self, raw_stdout: str) -> str:
        try:
            return "session result:\n" + self._serializer.serialize(
                self._loader.safe_load(raw_stdout), indent=2
            )
        except ValueError:
            return f"raw stdout (not valid JSON):\n{raw_stdout}"
