"""Reads published reports and provenance for completed bundled reviews."""

from collections.abc import Callable
from pathlib import Path

"""
solid-name: BundledReviewResults
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Reads a completed bundled review report and its persisted workflow provenance.
"""


class BundledReviewResults:
    def __init__(
        self,
        runs: Path,
        read_events: Callable[[Path], list[dict]],
        decode_report: Callable[[str], dict],
    ) -> None:
        self._decode_report = decode_report
        self._runs = runs
        self._read_events = read_events

    def read(self, run_id: str) -> tuple[dict, list[dict]]:
        directory = self._runs / run_id
        report = self._decode_report(
            (directory / "results/review/result.json").read_text()
        )
        return report, self._read_events(directory / "events.jsonl")
