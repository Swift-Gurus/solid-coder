from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.frontmatter.frontmatter_validation_scenario import (
    FRONTMATTER_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter_factory import (
    SourceIdentityRuleWorkflowStarterFactory,
)

"""
solid-name: TestFrontmatterVisibilityFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies that frontmatter metrics exclude private declarations and report unavailable outcomes for unsupported source.
"""


class TestFrontmatterVisibilityFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = FRONTMATTER_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()

    def test_metric_exclusion_is_derived_from_source_visibility(self):
        completed = self.harness.starter.start_for("private struct Helper {}")
        self.assertEqual(completed.status, "done", completed.error)
        self.assertEqual(
            [
                entry.value
                for entry in self.harness.results.rule_result(completed.run_id).metrics
            ],
            [0, 0, 0, 0, 0],
        )

    def test_unsupported_source_is_unavailable_without_model_classification(self):
        completed = self.harness.orchestrator.flow_start(
            "frontmatter",
            {
                "review_unit": {
                    "target": {
                        "name": "Unknown",
                        "code": "not parsed",
                        "source_identity": str(
                            self.harness.project_root / "Source.unknown"
                        ),
                    }
                }
            },
        )
        self.assertEqual(completed.status, "done", completed.error)
        result = self.harness.results.rule_result(completed.run_id)
        self.assertEqual(result.metrics, [])
        self.assertEqual(
            {entry.metric_id for entry in result.unavailable_metrics},
            {"FM-1", "FM-2", "FM-3", "FM-4", "FM-5"},
        )
