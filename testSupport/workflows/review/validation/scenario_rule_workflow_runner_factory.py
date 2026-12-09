"""Creates runners that answer analysis steps from scenario expectations."""

from testSupport.workflows.review.validation.rule_checkpoint_combiner import (
    RuleCheckpointCombiner,
)
from testSupport.workflows.review.validation.rule_scenario_analysis_advancer import (
    RuleScenarioAnalysisAdvancer,
)
from testSupport.workflows.review.validation.rule_validation_context import (
    RuleValidationContext,
)
from testSupport.workflows.review.validation.rule_workflow_completing import (
    RuleWorkflowCompleting,
)
from testSupport.workflows.review.validation.rule_workflow_runner import (
    RuleWorkflowRunner,
)
from testSupport.workflows.review.validation.rule_workflow_runner_making import (
    RuleWorkflowRunnerMaking,
)
from testSupport.workflows.review.validation.rule_workflow_running import (
    RuleWorkflowRunning,
)
from testSupport.workflows.review.validation.rule_workflow_starting import (
    RuleWorkflowStarting,
)

"""
solid-name: ScenarioRuleWorkflowRunnerFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow runners that answer analysis steps with the replies listed by a rule validation scenario.
"""


class ScenarioRuleWorkflowRunnerFactory(RuleWorkflowRunnerMaking):
    def make(
        self,
        context: RuleValidationContext,
        starter: RuleWorkflowStarting,
        completion: RuleWorkflowCompleting,
    ) -> RuleWorkflowRunning:
        return RuleWorkflowRunner(
            starter,
            RuleScenarioAnalysisAdvancer(
                context.orchestrator, context.scenario.analysis
            ),
            completion,
            RuleCheckpointCombiner(),
        )
