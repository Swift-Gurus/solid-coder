"""Creates runners for the ISP workflow."""

from testSupport.workflows.review.rules.isp.isp_member_analysis_advancer import (
    IspMemberAnalysisAdvancer,
)
from testSupport.workflows.review.validation.rule_checkpoint_combiner import (
    RuleCheckpointCombiner,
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
solid-name: IspWorkflowRunnerFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow runners that complete the interface-segregation rule from member classification replies.
"""


class IspWorkflowRunnerFactory(RuleWorkflowRunnerMaking):
    def make(
        self,
        context: RuleValidationContext,
        starter: RuleWorkflowStarting,
        completion: RuleWorkflowCompleting,
    ) -> RuleWorkflowRunning:
        return RuleWorkflowRunner(
            starter,
            IspMemberAnalysisAdvancer(context.orchestrator),
            completion,
            RuleCheckpointCombiner(),
        )
