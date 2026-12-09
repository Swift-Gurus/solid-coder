"""Answers the LSP substitutability analysis step."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.rules.lsp.lsp_contract_analysis_outputs import (
    LspContractAnalysisOutputs,
)
from testSupport.workflows.review.validation.rule_analysis_advancing import (
    RuleAnalysisAdvancing,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: LspContractAnalysisAdvancer
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Answers the substitutability analysis of an LSP run with replies derived from its prepared contract members.
"""


class LspContractAnalysisAdvancer(RuleAnalysisAdvancing):
    def __init__(
        self,
        orchestrator: FlowRunOrchestrating,
        outputs: LspContractAnalysisOutputs,
    ) -> None:
        self._orchestrator = orchestrator
        self._outputs = outputs

    def advance_through_analysis(
        self, started: FlowStartResult
    ) -> RuleWorkflowCheckpoint:
        step = next(
            ready
            for ready in started.steps
            if ready.step_id == "analyze_substitutability"
        )
        current = self._orchestrator.flow_next(
            {step.instance_id: self._outputs.output(started.run_id)}
        )
        return RuleWorkflowCheckpoint(
            run_id=started.run_id,
            result=current,
            prompts=[
                *(ready.prompt for ready in started.steps),
                *(ready.prompt for ready in current.steps),
            ],
            step_ids=[
                *(ready.step_id for ready in started.steps),
                *(ready.step_id for ready in current.steps),
            ],
        )
