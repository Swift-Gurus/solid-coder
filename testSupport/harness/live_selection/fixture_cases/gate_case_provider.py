"""Provides the established four write-gate invocations."""

from collections.abc import Iterable
from pathlib import Path

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.fixture_cases.gate_cases_providing import (
    FixtureGateCasesProviding,
)
from testSupport.harness.live_selection.live_gate_case_creating import (
    LiveGateCaseCreating,
)

"""
solid-name: FixtureGateCaseProvider
solid-category: unit-test
solid-description: Provides fixture-backed legacy and aggregate write-gate invocations.
"""


class FixtureGateCaseProvider(FixtureGateCasesProviding):
    def __init__(self, factory: LiveGateCaseCreating) -> None:
        self._factory = factory

    def gates(self, *, parallel: bool = False) -> Iterable[LiveCaseDefinition]:
        fixtures = [
            (
                Path(
                    "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-1/fixture-1.swift"
                ),
                Path(
                    "testSupport/integration-tests/hooks/write-gate/expectations/fixture-1.json"
                ),
            ),
            (
                Path(
                    "testSupport/integration-tests/hooks/write-gate/fixtures/fixture-2/fixture-2.swift"
                ),
                Path(
                    "testSupport/integration-tests/hooks/write-gate/expectations/fixture-2.json"
                ),
            ),
        ]
        modes = ("session", "subagent") if parallel else ("legacy", "workflow")
        for mode in modes:
            for source, expectation in fixtures:
                if parallel:
                    yield self._factory.gate(
                        "workflow", source, expectation, parallel_delegate=mode
                    )
                else:
                    yield self._factory.gate(mode, source, expectation)
