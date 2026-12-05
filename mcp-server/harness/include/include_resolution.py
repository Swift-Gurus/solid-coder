"""Defines the result of resolving workflow includes."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from harness.include.include_alias_group import IncludeAliasGroup
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode

"""
solid-name: IncludeResolution
solid-category: model
solid-spec: [SPEC-027, SPEC-035, SPEC-080]
solid-description: Carries resolved include steps, alias groups, source provenance, and root execution mode.
"""


@dataclass(frozen=True)
class IncludeResolution:
    steps: list[dict] = field(default_factory=list)
    alias_groups: list[IncludeAliasGroup] = field(default_factory=list)
    include_chain: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    workflow_ids: list[str] = field(default_factory=list)
    root_execution: WorkflowExecutionMode | None = None

    def with_root_execution(
        self, execution: WorkflowExecutionMode
    ) -> IncludeResolution:
        return replace(self, root_execution=execution)
