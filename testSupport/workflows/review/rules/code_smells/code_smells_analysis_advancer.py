"""Answers the Code Smells declaration classification step."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.rules.code_smells.code_smells_declaration_responses import (
    CodeSmellsDeclarationResponses,
)
from testSupport.workflows.review.validation.rule_analysis_advancing import (
    RuleAnalysisAdvancing,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: CodeSmellsAnalysisAdvancer
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Answers the Code Smells declaration classification step with generated replies and requires the run to complete.
"""


class CodeSmellsAnalysisAdvancer(RuleAnalysisAdvancing):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        responses: CodeSmellsDeclarationResponses,
    ) -> None:
        self._orchestrator = orchestrator
        self._responses = responses

    def advance_through_analysis(
        self, started: FlowStartResult
    ) -> RuleWorkflowCheckpoint:
        if started.error is not None or [step.step_id for step in started.steps] != [
            "classify_declarations"
        ]:
            raise AssertionError(f"Unexpected start: {started.error} {started.steps}")
        completed = self._orchestrator.flow_next(
            {started.steps[0].instance_id: self._responses.response(started.run_id)}
        )
        if completed.status != "done":
            raise AssertionError(f"{completed.status} != 'done': {completed.error}")
        return RuleWorkflowCheckpoint(
            run_id=started.run_id,
            result=completed,
            prompts=[step.prompt for step in started.steps],
            step_ids=[step.step_id for step in started.steps],
        )
