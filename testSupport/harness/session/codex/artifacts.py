"""Coordinates runtime preservation and execution-evidence recording."""

from collections.abc import Callable
from pathlib import Path

"""
solid-name: CodexSessionArtifacts
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates durable runtime and execution-evidence capture for integration sessions.
"""


class CodexSessionArtifacts:
    def __init__(
        self,
        preserve: Callable[[Path, Path], None],
        evidence: Callable[[Path, float, bool], None],
        clock: Callable[[], float],
    ) -> None:
        self._preserve = preserve
        self._evidence = evidence
        self._clock = clock

    def capture(
        self,
        home: Path,
        artifacts: Path,
        execution_started: float | None,
        require_transcript: bool,
    ) -> None:
        self._preserve(home, artifacts)
        if execution_started is not None:
            self._evidence(
                artifacts, self._clock() - execution_started, require_transcript
            )
