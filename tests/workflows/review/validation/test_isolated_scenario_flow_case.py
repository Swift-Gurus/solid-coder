from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_validation_scenario import (
    STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.isolated_scenario_flow_case import (
    IsolatedScenarioFlowCase,
)

"""
solid-name: TestIsolatedScenarioFlowCase
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies that adjusting a rule scenario inside one flow test leaves the shared class scenario untouched for other tests.
"""


class TestIsolatedScenarioFlowCase(IsolatedScenarioFlowCase):
    __test__ = True

    PROJECT_ROOT = Path(__file__).resolve().parents[4]
    SCENARIO = STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO

    def test_mutating_test_scenario_leaves_class_scenario_unchanged(self) -> None:
        original_output = STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO.analysis[
            0
        ].output.copy()

        self.SCENARIO.analysis[0].output["models"] = []

        self.assertEqual(
            STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO.analysis[0].output,
            original_output,
        )
