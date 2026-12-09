"""Creates runners for the LSP workflow."""

from testSupport.workflows.review.rules.lsp.lsp_contract_analysis_advancer import (
    LspContractAnalysisAdvancer,
)
from testSupport.workflows.review.rules.lsp.lsp_contract_analysis_outputs import (
    LspContractAnalysisOutputs,
)
from testSupport.workflows.review.rules.lsp.lsp_contract_members_reader import (
    LspContractMembersReader,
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
solid-name: LspWorkflowRunnerFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow runners that complete the Liskov substitution rule from analysis replies derived from its prepared contract members.
"""


class LspWorkflowRunnerFactory(RuleWorkflowRunnerMaking):
    def make(
        self,
        context: RuleValidationContext,
        starter: RuleWorkflowStarting,
        completion: RuleWorkflowCompleting,
    ) -> RuleWorkflowRunning:
        outputs = LspContractAnalysisOutputs(
            LspContractMembersReader(context.project_root), starter.fixture().name
        )
        return RuleWorkflowRunner(
            starter,
            LspContractAnalysisAdvancer(context.orchestrator, outputs),
            completion,
            RuleCheckpointCombiner(),
        )
