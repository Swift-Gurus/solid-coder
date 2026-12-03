"""Defines a named group of expanded workflow-step identifiers."""

from __future__ import annotations

from dataclasses import dataclass, field

from harness.condition.condition_declaration import ConditionDeclaration
from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget
from harness.iteration.for_each_declaration import ForEachDeclaration
from harness.rule.combined_rule_presentation import CombinedRulePresentation
from harness.rule.included_rule_workflow import IncludedRuleWorkflow
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_input_binding import WorkflowInputBinding
from harness.workflow.workflow_output_declaration import WorkflowOutputDeclaration
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode

"""
solid-name: IncludeAliasGroup
solid-category: model
solid-spec: [SPEC-027, SPEC-035]
solid-description: Represents one workflow include alias and its expanded member-step identifiers.
"""


@dataclass(frozen=True)
class IncludeAliasGroup:
    alias: str
    member_ids: list[str]
    authored_alias: str = ""
    owner_alias: str | None = None
    runtime_owner_instance_id: str | None = None
    depends_on: list[str] = field(default_factory=list)
    for_each: ForEachDeclaration | None = None
    input_bindings: list[WorkflowInputBinding] = field(default_factory=list)
    condition: ConditionDeclaration | None = None
    rule_workflow: IncludedRuleWorkflow | None = None
    outputs: list[WorkflowOutputDeclaration] = field(default_factory=list)
    execution: WorkflowExecutionMode = WorkflowExecutionMode.GRANULAR
    presentation: WorkflowPresentationMode = WorkflowPresentationMode.INDIVIDUAL
    combined_presentation: CombinedRulePresentation | None = None
    execution_declared: bool = False
    presentation_declared: bool = False
    delegation: WorkflowDelegationTarget | None = None
    member_aliases: list[str] = field(default_factory=list)
    parallel_boundary: bool = False
    parallel_ancestors: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.authored_alias:
            object.__setattr__(self, "authored_alias", self.alias)
