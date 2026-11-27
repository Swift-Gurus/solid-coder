from pathlib import Path
from typing import Protocol

from findings.review_violation import ReviewViolation
from harness.review.review_result import ReviewResult

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext

"""
solid-name: LiveGateEvidenceReading
solid-category: abstraction
solid-description: Contract for reading typed saved workflow evidence.
"""


class LiveGateEvidenceReading(Protocol):
    def read(self, directory: Path, source: str) -> dict: ...


"""
solid-name: LiveGateChecksVerifying
solid-category: abstraction
solid-description: Contract for verifying fixture-owned evidence checks.
"""


class LiveGateChecksVerifying(Protocol):
    def verify_checks(self, document: dict, checks: list[LiveReviewCheck]) -> None: ...


"""
solid-name: LiveGateWorkflowEvidenceBuilding
solid-category: abstraction
solid-description: Contract for projecting workflow findings and provenance for fixture checks.
"""


class LiveGateWorkflowEvidenceBuilding(Protocol):
    def build(
        self, run_directory: Path, source: str, denial: str, result: ReviewResult
    ) -> dict: ...


"""
solid-name: LegacyGateFindingsWriting
solid-category: abstraction
solid-description: Contract for preparing persisted legacy findings scenarios.
"""


class LegacyGateFindingsWriting(Protocol):
    def write(
        self,
        case: LiveGateContext,
        violations: dict[str, tuple[ReviewViolation, ...]] | None = None,
    ) -> None: ...
