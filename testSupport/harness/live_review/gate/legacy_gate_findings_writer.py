import json
from dataclasses import asdict

from findings.review_violation import ReviewViolation
from submission_fixtures import make_file, make_partial_output, make_unit

from testSupport.harness.live_review.assertions.expectation import FULL_HEALTH_RULES
from testSupport.harness.live_review.gate.live_gate_context import LiveGateContext
from testSupport.harness.live_review.gate.live_gate_findings_contracts import (
    LegacyGateFindingsWriting,
)

"""
solid-name: LegacyGateFindingsWriter
solid-category: unit-test
solid-description: Prepares isolated legacy review records for live-review tests.
"""


class LegacyGateFindingsWriter(LegacyGateFindingsWriting):
    def write(
        self,
        case: LiveGateContext,
        violations: dict[str, tuple[ReviewViolation, ...]] | None = None,
    ) -> None:
        for principle in FULL_HEALTH_RULES:
            units = []
            for name in case.EXPECTED_UNIT_NAMES:
                unit = make_unit(name, "class", {})
                unit["violations"] = [
                    asdict(violation)
                    for violation in (violations or {}).get(principle, ())
                ]
                units.append(unit)
            document = make_partial_output(
                [make_file(str(case.project.review_target), units)]
            )
            directory = case.audit / principle
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "review-output.json").write_text(
                json.dumps(document), encoding="utf-8"
            )
