"""Executes an isolated flow-session ownership check."""

from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: FlowScopingExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates isolated flow sessions and ownership verification.
"""


class FlowScopingExecution:
    def __init__(
        self,
        runs: Path,
        clean: Callable[[], None],
        session: Callable[[], LiveSessionResult],
        verify: Callable[[LiveSessionResult, set[Path]], None],
    ) -> None:
        self._runs = runs
        self._clean = clean
        self._session = session
        self._verify = verify

    def run(self) -> None:
        self._clean()
        try:
            before = set(self._runs.glob("*/events.jsonl"))
            self._verify(self._session(), before)
        finally:
            self._clean()
