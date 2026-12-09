import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))

from testSupport.workflows.review.rules.code_smells.code_smells_declaration_responses import (
    CodeSmellsDeclarationResponses,
)
from testSupport.workflows.review.rules.code_smells.code_smells_validation_scenario import (
    CODE_SMELLS_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.code_smells.code_smells_workflow_runner_factory import (
    CodeSmellsWorkflowRunnerFactory,
)
from testSupport.workflows.review.rules.code_smells.selected_declaration_reader import (
    SelectedDeclarationReader,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)
from testSupport.workflows.review.validation.source_identity_rule_workflow_starter_factory import (
    SourceIdentityRuleWorkflowStarterFactory,
)

"""
solid-name: TestCodeSmellsClassificationFlow
solid-category: integration-test
solid-spec: [SPEC-066, SPEC-083]
solid-description: Verifies Code Smells classification recovery, build-system exclusions, and unavailable outcomes for unsupported source.
"""


class TestCodeSmellsClassificationFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = CODE_SMELLS_VALIDATION_SCENARIO
    STARTERS = SourceIdentityRuleWorkflowStarterFactory()
    RUNNERS = CodeSmellsWorkflowRunnerFactory()

    def setUp(self):
        super().setUp()
        self.responses = CodeSmellsDeclarationResponses(
            SelectedDeclarationReader(self.harness.project_root),
            self.harness.fixture.name,
        )

    def test_rejects_missing_evidence_then_accepts_complete_correction(self):
        ready = self.harness.starter.start()
        output = self.responses.response(ready.run_id)
        del output["classifications"][0]["additional_info"]["evidence"]
        pending = self.harness.orchestrator.flow_next(
            {ready.steps[0].instance_id: output}
        )
        self.assertEqual(pending.status, "ready")
        self.assertIn("evidence", pending.steps[0].rejection_reason)
        done = self.harness.orchestrator.flow_next(
            {pending.steps[0].instance_id: self.responses.response(ready.run_id)}
        )
        self.assertEqual(done.status, "done", done.error)

    def test_incomplete_identity_coverage_reopens_classifier_and_corrected_submission_scores(
        self,
    ):
        ready = self.harness.starter.start()
        output = self.responses.response(ready.run_id)
        output["classifications"].pop()
        pending = self.harness.orchestrator.flow_next(
            {ready.steps[0].instance_id: output}
        )
        self.assertEqual(pending.status, "ready", pending.error)
        self.assertEqual(
            [step.step_id for step in pending.steps], ["classify_declarations"]
        )
        self.assertIn("missing", pending.steps[0].rejection_reason)
        self.assertIn("complete replacement", pending.steps[0].rejection_reason)
        self.assertFalse(
            (
                self.harness.project_root
                / "runs"
                / ready.run_id
                / "results/review/result.json"
            ).exists()
        )
        done = self.harness.orchestrator.flow_next(
            {pending.steps[0].instance_id: self.responses.response(ready.run_id)}
        )
        self.assertEqual(done.status, "done", done.error)
        self.assertEqual(
            [
                entry.value
                for entry in self.harness.results.rule_result(ready.run_id).metrics
            ],
            [1, 2, 1],
        )

    def test_build_dsl_excludes_static_logic_and_local_types_not_independent_boundaries(
        self,
    ):
        ready = self.harness.starter.start()
        output = self.responses.response(ready.run_id)
        output["file_context"]["is_build_dsl"] = True
        done = self.harness.orchestrator.flow_next({ready.steps[0].instance_id: output})
        self.assertEqual(done.status, "done", done.error)
        self.assertEqual(
            [
                entry.value
                for entry in self.harness.results.rule_result(ready.run_id).metrics
            ],
            [0, 2, 0],
        )

    def test_unsupported_source_remains_unavailable_without_model_classification(self):
        ready = self.harness.orchestrator.flow_start(
            "code-smells",
            {
                "review_unit": {
                    "target": {
                        "name": "Unsupported",
                        "source_identity": str(
                            self.harness.project_root / "Source.unknown"
                        ),
                        "code": "not parsed",
                    }
                }
            },
        )
        self.assertEqual(ready.status, "done", ready.error)
        result = self.harness.results.rule_result(ready.run_id)
        self.assertEqual(result.metrics, [])
        self.assertEqual(
            {entry.metric_id for entry in result.unavailable_metrics},
            {"CS-1", "CS-2", "CS-3"},
        )
