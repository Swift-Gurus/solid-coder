from collections.abc import Callable, Hashable
from collections.abc import Set as AbstractSet
from pathlib import Path
from unittest import TestCase

from harness.review.review_result import ReviewResult

from testSupport.harness.live_review.gate.live_gate_fixture_contracts import (
    LiveGateRuleCoverageVerifying,
)
from testSupport.harness.live_review.gate.live_gate_workflow_eligibility import (
    RuleCoverage,
)

"""
solid-name: LiveGateRuleCoverageVerification
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies observed rules match required source or fixture coverage.
"""


class LiveGateRuleCoverageVerification(LiveGateRuleCoverageVerifying):
    def __init__(self, assertions: TestCase) -> None:
        self._assertions = assertions

    def verify(
        self, observed: AbstractSet[Hashable], required: AbstractSet[Hashable]
    ) -> None:
        self._assertions.assertEqual(observed, required)

    def verify_workflow(
        self,
        project_root: Path | None,
        document: dict,
        result: ReviewResult,
        *,
        project: Callable[[Path | None, dict, ReviewResult], RuleCoverage],
    ) -> None:
        self.verify(*project(project_root, document, result))
