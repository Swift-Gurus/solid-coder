"""Defines the nested execution scope of one included workflow instance."""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.condition.condition_declaration import ConditionDeclaration
from harness.include.included_workflow_step_identities import (
    IncludedWorkflowStepIdentities,
)
from harness.iteration.for_each_declaration import ForEachDeclaration
from harness.rule.combined_rule_presentation import CombinedRulePresentation
from harness.rule.included_rule_workflow import IncludedRuleWorkflow
from harness.workflow.workflow_context_values import WorkflowContextValues
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: IncludedWorkflowInstance
solid-category: model
solid-spec: [SPEC-037]
solid-description: Represents the execution scope of one materialized included workflow.
"""


@dataclass(frozen=True)
class IncludedWorkflowInstance:
    alias: str
    instance_id: str
    source_index: int
    source_item: object
    owner_instance_id: str | None = None
    condition: ConditionDeclaration | None = None
    condition_context: WorkflowRunContext = field(default_factory=WorkflowRunContext)
    inputs: WorkflowContextValues[object] = field(default_factory=WorkflowContextValues)
    steps: IncludedWorkflowStepIdentities = field(
        default_factory=IncludedWorkflowStepIdentities
    )
    rule_workflow: IncludedRuleWorkflow | None = None
    for_each: ForEachDeclaration | None = None
    execution: WorkflowExecutionMode = WorkflowExecutionMode.GRANULAR
    presentation: WorkflowPresentationMode = WorkflowPresentationMode.INDIVIDUAL
    combined_presentation: CombinedRulePresentation | None = None
