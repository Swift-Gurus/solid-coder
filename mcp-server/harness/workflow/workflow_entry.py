"""Defines the closed set of supported workflow entries."""

from harness.include.workflow_include_entry import WorkflowIncludeEntry
from harness.step.step_declaration import StepDeclaration
from harness.workflow.inline_workflow_group import InlineWorkflowGroup
from harness.workflow.uses_workflow_entry import UsesWorkflowEntry

WorkflowEntry = (
    StepDeclaration | WorkflowIncludeEntry | UsesWorkflowEntry | InlineWorkflowGroup
)
