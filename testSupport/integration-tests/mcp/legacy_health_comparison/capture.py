"""Preserves legacy diagnostics and records the original timing boundary."""

import shutil
from collections.abc import Callable
from pathlib import Path

from legacy_health_comparison.prepared_run import PreparedLegacyComparison

"""
solid-name: LegacyComparisonCapture
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Preserves legacy comparison diagnostics and records elapsed execution evidence.
"""


class LegacyComparisonCapture:
    def __init__(
        self,
        runtime: Callable[[Path, Path], None],
        evidence: Callable[[Path, float, bool], None],
        clock: Callable[[], float],
    ) -> None:
        self._runtime = runtime
        self._evidence = evidence
        self._clock = clock

    def capture(
        self,
        prepared: PreparedLegacyComparison,
        home: Path,
        started: float | None,
        require_transcript: bool,
    ) -> float:
        artifacts = prepared.artifact_directory
        self._runtime(home, artifacts)
        outputs = set(prepared.health_root.glob("health-*")) - prepared.before
        for output in outputs:
            destination = (
                artifacts / "health-output"
                if len(outputs) == 1
                else artifacts / "health-outputs" / output.name
            )
            shutil.copytree(output, destination)
        if started is None:
            return 0.0
        elapsed = self._clock() - started
        self._evidence(artifacts, elapsed, require_transcript)
        return elapsed
