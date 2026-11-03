"""Runs one comparison with unconditional capture and environment cleanup."""

import sys
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

from hc_checker import HealthChecking
from legacy_health_comparison.execution_result import LegacyComparisonExecutionResult
from legacy_health_comparison.prepared_run import PreparedLegacyComparison
from legacy_health_comparison.settings import LegacyComparisonSettings

"""
solid-name: LegacyComparisonExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Executes a legacy comparison with unconditional diagnostic capture and environment cleanup.
"""


class LegacyComparisonExecution:
    def __init__(
        self,
        checker: Callable[..., HealthChecking],
        authenticate: Callable[[Path], None],
        activate: Callable[[Path, Path], None],
        preserve_environment: Callable[[], AbstractContextManager],
        new_home: Callable[[], AbstractContextManager[str]],
        profile_environment: Callable[[Path | None], AbstractContextManager],
        capture: Callable[[PreparedLegacyComparison, Path, float | None, bool], float],
        clock: Callable[[], float],
    ) -> None:
        self._checker = checker
        self._authenticate = authenticate
        self._activate = activate
        self._preserve_environment = preserve_environment
        self._new_home = new_home
        self._profile_environment = profile_environment
        self._capture = capture
        self._clock = clock

    def run(
        self,
        prepared: PreparedLegacyComparison,
        settings: LegacyComparisonSettings,
        parent_session_id: str,
    ) -> LegacyComparisonExecutionResult:
        started: float | None = None
        with self._new_home() as directory, self._preserve_environment():
            home = Path(directory)
            try:
                self._authenticate(home)
                self._activate(home, prepared.source_project.root)
                started = self._clock()
                with self._profile_environment(prepared.profile.profile_path):
                    violations = self._checker(
                        project_root=prepared.source_project.root
                    ).check(
                        prepared.source_project.review_target.read_text(
                            encoding="utf-8"
                        ),
                        str(prepared.source_project.review_target),
                        "Swift",
                        parent_session_id,
                        principle_names=settings.rule_ids,
                    )
            finally:
                failure = sys.exception()
                try:
                    elapsed = self._capture(prepared, home, started, failure is None)
                except Exception as capture_error:
                    if failure is None:
                        raise
                    failure.add_note(f"Runtime capture failed: {capture_error}")
        return LegacyComparisonExecutionResult(violations, elapsed)
