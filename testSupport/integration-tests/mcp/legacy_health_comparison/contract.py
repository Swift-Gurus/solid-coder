"""Coordinates the existing legacy comparison contract."""

from collections.abc import Callable

from legacy_health_comparison.execution_result import LegacyComparisonExecutionResult
from legacy_health_comparison.prepared_run import PreparedLegacyComparison
from legacy_health_comparison.settings import LegacyComparisonSettings

"""
solid-name: LegacyComparisonContract
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates configured legacy comparison execution and verification.
"""


class LegacyComparisonContract:
    def __init__(
        self,
        prepare: Callable[[LegacyComparisonSettings], PreparedLegacyComparison],
        execute: Callable[
            [PreparedLegacyComparison, LegacyComparisonSettings, str],
            LegacyComparisonExecutionResult,
        ],
        verify: Callable[
            [
                PreparedLegacyComparison,
                LegacyComparisonSettings,
                LegacyComparisonExecutionResult,
            ],
            None,
        ],
    ) -> None:
        self._prepare = prepare
        self._execute = execute
        self._verify = verify

    def run(self, settings: LegacyComparisonSettings, parent_session_id: str) -> None:
        prepared = self._prepare(settings)
        result = self._execute(prepared, settings, parent_session_id)
        self._verify(prepared, settings, result)
