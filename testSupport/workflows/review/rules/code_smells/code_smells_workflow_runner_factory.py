"""Creates runners for the Code Smells workflow."""

from testSupport.workflows.review.rules.code_smells.code_smells_analysis_advancer import (
    CodeSmellsAnalysisAdvancer,
)
from testSupport.workflows.review.rules.code_smells.code_smells_declaration_responses import (
    CodeSmellsDeclarationResponses,
)
from testSupport.workflows.review.rules.code_smells.selected_declaration_reader import (
    SelectedDeclarationReader,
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
solid-name: CodeSmellsWorkflowRunnerFactory
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Creates workflow runners that complete the Code Smells rule from one fake declaration classification reply.
"""


class CodeSmellsWorkflowRunnerFactory(RuleWorkflowRunnerMaking):
    def make(
        self,
        context: RuleValidationContext,
        starter: RuleWorkflowStarting,
        completion: RuleWorkflowCompleting,
    ) -> RuleWorkflowRunning:
        responses = CodeSmellsDeclarationResponses(
            SelectedDeclarationReader(context.project_root), starter.fixture().name
        )
        return RuleWorkflowRunner(
            starter,
            CodeSmellsAnalysisAdvancer(context.orchestrator, responses),
            completion,
            RuleCheckpointCombiner(),
        )
