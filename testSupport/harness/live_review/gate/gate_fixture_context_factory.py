"""Constructs cases for offline gate coverage verification."""

from pathlib import Path
from unittest import TestCase

from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext

"""
solid-name: GateFixtureContextFactory
solid-category: unit-test
solid-description: Creates isolated gate fixture cases for coverage verification.
"""


class GateFixtureContextFactory:
    def __init__(self, repository: Path) -> None:
        self._repository = repository

    def make(
        self, assertions: TestCase, mode: str, fixture_number: int = 2
    ) -> LiveGateContext:
        case = LiveGateContext(
            PROJECT_ROOT=self._repository,
            MODEL_PROFILE="codex",
            FIXTURE=self._repository
            / f"testSupport/integration-tests/hooks/write-gate/fixtures/fixture-{fixture_number}/fixture-{fixture_number}.swift",
            EXPECTATION_PATHS=(
                self._repository
                / f"testSupport/integration-tests/hooks/write-gate/expectations/fixture-{fixture_number}.json",
            ),
            HEALTH_CHECK_MODE=mode,
        )
        case.assertions = assertions
        return case
