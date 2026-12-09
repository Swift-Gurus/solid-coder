import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(_PROJECT_ROOT / "mcp-server"))
sys.path.insert(0, str(_PROJECT_ROOT / "testSupport/harness"))

from harness.run.event_replayer import EventParser

from testSupport.harness.workflow.event_reader import FlowRunEventReader
from testSupport.workflows.review.rules.isp.isp_validation_scenario import (
    ISP_VALIDATION_SCENARIO,
)
from testSupport.workflows.review.rules.isp.isp_workflow_runner_factory import (
    IspWorkflowRunnerFactory,
)
from testSupport.workflows.review.rules.isp.isp_workflow_starter_factory import (
    IspWorkflowStarterFactory,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: TestISPPromptFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-057, SPEC-083]
solid-description: Verifies the member classification instructions presented to the model and the repository evidence reduced by the engine for the ISP rule.
"""


class TestISPPromptFlow(RuleValidationFlowCase):
    __test__ = True
    PROJECT_ROOT = _PROJECT_ROOT
    SCENARIO = ISP_VALIDATION_SCENARIO
    STARTERS = IspWorkflowStarterFactory()
    RUNNERS = IspWorkflowRunnerFactory()

    def test_repository_evidence_is_reduced_without_model_owned_metrics(self) -> None:
        checkpoint = self.harness.runner.analyze()
        events = FlowRunEventReader(EventParser()).read(
            self.harness.project_root / "runs" / checkpoint.run_id / "events.jsonl"
        )
        completed = [
            event for event in events if event.get("event") == "step_completed"
        ]
        self.assertEqual([event["step_id"] for event in completed].count("discover"), 1)
        self.assertEqual(
            [event["step_id"] for event in completed].count("prepare_context"), 1
        )
        self.assertFalse(
            any(event["step_id"].endswith(".match") for event in completed)
        )
        self.assertEqual(
            {
                event["step_id"]: event["outputs"]["value"]
                for event in completed
                if event["step_id"]
                in {metric.step_id for metric in self.SCENARIO.metrics}
            },
            {"width": 10, "responsibilities": 2, "stakeholders": 1},
        )
        self.assertIn("func open", " ".join(checkpoint.prompts))

    def test_uses_canonical_rule_detection_and_exception_instructions(self) -> None:
        checkpoint = self.harness.runner.complete()
        prompts = " ".join(" ".join(checkpoint.prompts).split())
        for classification in [
            "action",
            "responsibility",
            "stakeholder",
            "is_exception",
            "UNABLE_TO_VERIFY",
        ]:
            self.assertIn(classification, prompts)
        for exception in [
            "marker protocols",
            "composition protocols",
            "@objc",
            "test code",
        ]:
            self.assertIn(exception, prompts.lower())
        self.assertIn(
            "Default implementations do not exempt additional exposed behavior.",
            prompts,
        )
        self.assertNotIn("usage_vector", prompts)
        self.assertNotIn("coverage_entries", prompts)
        self.assertNotIn("Calculate coverage", prompts)
        self.assertEqual(
            self.harness.results.rule_result(checkpoint.run_id).unavailable_metrics,
            [],
        )
