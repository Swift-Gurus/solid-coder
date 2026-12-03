"""Defines one resolved source of an include or inline group entry."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from harness.delegation.workflow_delegation_target import WorkflowDelegationTarget
from harness.include.workflow_include_runtime import WorkflowIncludeRuntime
from harness.rule.included_rule_workflow import IncludedRuleWorkflow
from harness.workflow.workflow_output_declaration import WorkflowOutputDeclaration

"""
solid-name: IncludeSource
solid-category: model
solid-spec: [SPEC-027, SPEC-035]
solid-description: Represents one resolved reusable workflow entry selected for inclusion.
"""


@dataclass(frozen=True)
class IncludeSource:
    alias: str
    steps: list[dict]
    flow_path: str
    runtime: WorkflowIncludeRuntime = field(default_factory=WorkflowIncludeRuntime)
    identity: str | None = None
    label: str | None = None
    source_path: str | None = None
    workflow_id: str | None = None
    rule_workflow: IncludedRuleWorkflow | None = None
    outputs: list[WorkflowOutputDeclaration] = field(default_factory=list)
    selection: str | None = None
    delegation: WorkflowDelegationTarget | None = None

    def with_delegation(self, delegation: WorkflowDelegationTarget) -> IncludeSource:
        return replace(self, delegation=delegation)
