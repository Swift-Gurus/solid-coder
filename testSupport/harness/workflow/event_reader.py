"""Reads complete persisted flow logs through the production event parser."""

from pathlib import Path

from harness.run.event_replayer import EventParsing

"""
solid-name: FlowRunEventReader
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Reads complete persisted flow event records for contract verification.
"""


class FlowRunEventReader:
    def __init__(self, parser: EventParsing) -> None:
        self._parser = parser

    def read(self, path: Path) -> list[dict]:
        lines = path.read_text(encoding="utf-8").splitlines()
        events = self._parser.parse(lines)
        if len(events) != sum(bool(line.strip()) for line in lines):
            raise ValueError(f"Incomplete parsing of persisted flow events: {path}")
        return events
