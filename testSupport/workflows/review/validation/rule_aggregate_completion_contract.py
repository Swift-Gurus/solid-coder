"""Defines single-turn completion of a rule reviewed in an aggregate batch."""

from testSupport.workflows.review.validation.aggregate_rule_batch_starter import (
    AggregateRuleBatchStarter,
)
from testSupport.workflows.review.validation.aggregate_rule_batch_submitter import (
    AggregateRuleBatchSubmitter,
)
from testSupport.workflows.review.validation.aggregate_rule_workflow_writer import (
    AggregateRuleWorkflowWriter,
)
from testSupport.workflows.review.validation.rule_validation_flow_case import (
    RuleValidationFlowCase,
)

"""
solid-name: RuleAggregateCompletionContract
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Verifies a rule included in an aggregate batch completes after exactly one valid combined model submission and issues no further model turn.
"""


class RuleAggregateCompletionContract(RuleValidationFlowCase):
    def test_aggregate_rule_completes_after_one_valid_submission(self) -> None:
        started = AggregateRuleBatchStarter(
            self.harness.orchestrator,
            AggregateRuleWorkflowWriter(self.harness.project_root),
            self.SCENARIO.workflow_id,
            self.harness.fixture.name,
        ).start()

        completed = AggregateRuleBatchSubmitter(self.harness.orchestrator).submit(
            started, self.SCENARIO.analysis
        )

        self.assertEqual(completed.status, "done", completed.error)
        self.assertEqual(completed.steps, [])
