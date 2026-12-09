from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.lsp.lsp_contract_members_reader import (
    LspContractMembersReader,
)
from testSupport.workflows.review.rules.lsp.lsp_flow_case import LspFlowCase
from testSupport.workflows.review.rules.lsp.lsp_unit_preparer import LspUnitPreparer
from testSupport.workflows.review.validation.parameters_rule_workflow_starter import (
    ParametersRuleWorkflowStarter,
)

_CATALOG = """protocol CatalogServing {
    func load() -> String
    func reset()
}
class Catalog: CatalogServing {
    func load() -> String { "catalog" }
    func reset() { fatalError("Reset is unsupported") }
}
"""

"""
solid-name: TestLSPRecoveryFlow
solid-category: unit-test
solid-spec: [SPEC-039, SPEC-055, SPEC-057, SPEC-083]
solid-description: Verifies that missing contract classifications are rejected before scoring and corrected submissions publish the fatal call finding.
"""


class TestLSPRecoveryFlow(LspFlowCase):
    __test__ = True

    def test_missing_contract_classifications_reject_before_scoring_then_recover(
        self,
    ) -> None:
        orchestrator = self.harness.orchestrator
        members = LspContractMembersReader(self.harness.project_root)
        prepared = LspUnitPreparer(self.harness.project_root).prepare(
            _CATALOG, "Catalog.swift", {"Catalog"}
        )
        started = ParametersRuleWorkflowStarter(orchestrator, "lsp", prepared).start()
        self.assertIsNone(started.error, started.error)
        self.assertEqual(
            [step.step_id for step in started.steps], ["analyze_substitutability"]
        )

        rejected = orchestrator.flow_next(
            {
                started.steps[0].instance_id: {
                    "has_inheritance": False,
                    "relationship_terms": ["Catalog"],
                    "contract_implementations": [],
                },
            }
        )

        self.assertEqual(
            [step.step_id for step in rejected.steps],
            ["analyze_substitutability"],
            "Missing implementation classifications must not advance to scoring.",
        )
        self.assertIn("load", rejected.steps[0].rejection_reason)
        self.assertIn("reset", rejected.steps[0].rejection_reason)
        meaningful = {
            "member": next(
                member.identity
                for member in members.read(started.run_id).members
                if member.name == "load"
            ),
            "classification": "MEANINGFUL",
            "evidence": 'func load() -> String { "catalog" }',
        }
        pending = orchestrator.flow_next(
            {
                rejected.steps[0].instance_id: {
                    "has_inheritance": False,
                    "relationship_terms": ["Catalog"],
                    "contract_implementations": [meaningful],
                },
            }
        )

        self.assertEqual(
            [step.step_id for step in pending.steps], ["analyze_substitutability"]
        )
        self.assertIn("reset", pending.steps[0].rejection_reason)
        classified = orchestrator.flow_next(
            {
                pending.steps[0].instance_id: {
                    "has_inheritance": False,
                    "relationship_terms": ["Catalog"],
                    "contract_implementations": [
                        meaningful,
                        {
                            "member": next(
                                member.identity
                                for member in members.read(started.run_id).members
                                if member.name == "reset"
                            ),
                            "classification": "FATAL",
                            "evidence": 'func reset() { fatalError("Reset is unsupported") }',
                        },
                    ],
                },
            }
        )
        self.assertEqual(
            [step.step_id for step in classified.steps], ["classify_exception"]
        )
        completed = orchestrator.flow_next(
            {
                classified.steps[0].instance_id: {
                    "is_exception": False,
                    "additional_info": {
                        "reasoning": "Catalog provides behavior and is not a NoOp object.",
                        "evidence": "load returns a value; reset crashes instead of fulfilling its contract.",
                    },
                },
            }
        )

        self.assertEqual(completed.status, "done", completed.error)
        fatal = next(
            metric
            for metric in self.harness.results.rule_result(started.run_id).metrics
            if metric.metric_id == "LSP-3"
        )
        self.assertEqual(fatal.value, 1)
        self.assertEqual(fatal.severity, "SEVERE")
