"""Answers the ISP member classification steps."""

from harness.flow.flow_start_result import FlowStartResult
from harness.run.flow_run_orchestrating import FlowRunOrchestrating

from testSupport.workflows.review.validation.rule_analysis_advancing import (
    RuleAnalysisAdvancing,
)
from testSupport.workflows.review.validation.rule_workflow_checkpoint import (
    RuleWorkflowCheckpoint,
)

"""
solid-name: IspMemberAnalysisAdvancer
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Answers every pending interface member classification batch with verified read and write member replies until the run finishes.
"""


class IspMemberAnalysisAdvancer(RuleAnalysisAdvancing):
    def __init__(self, orchestrator: FlowRunOrchestrating) -> None:
        self._orchestrator = orchestrator

    def advance_through_analysis(
        self, started: FlowStartResult
    ) -> RuleWorkflowCheckpoint:
        current = started
        if current.error is not None:
            raise AssertionError(current.error)
        prompts: list[str] = []
        step_ids: list[str] = []
        while current.steps and not all(
            step.step_id == "classify_exception" for step in current.steps
        ):
            prompts.extend(step.prompt for step in current.steps)
            step_ids.extend(step.step_id for step in current.steps)
            submissions = {}
            for index, step in enumerate(current.steps):
                if step.step_id != "classify_members":
                    raise AssertionError(f"Unexpected step {step.step_id}")
                submissions[step.batch.label] = {
                    "assessment": {
                        "verification": "VERIFIED",
                        "action": "read" if index < 5 else "write",
                        "responsibility": "reading" if index < 5 else "writing",
                        "stakeholder": "document users",
                        "is_exception": False,
                        "additional_info": {
                            "reasoning": "This declaration serves document reading or writing.",
                            "evidence": step.batch.label,
                        },
                    },
                }
            current = self._orchestrator.flow_next(submissions)
            if current.error is not None:
                raise AssertionError(current.error)
        if [step.step_id for step in current.steps] != ["classify_exception"]:
            raise AssertionError(f"Unexpected steps {current.steps}")
        prompts.extend(step.prompt for step in current.steps)
        step_ids.extend(step.step_id for step in current.steps)
        return RuleWorkflowCheckpoint(
            run_id=started.run_id, result=current, prompts=prompts, step_ids=step_ids
        )
