"""Coordinates recursive expansion of workflow includes and inline groups."""

from __future__ import annotations

from harness.delegation.delegation_ancestry import DelegationAncestry
from harness.include.include_resolution import IncludeResolution
from harness.include.include_resolving import IncludeResolving
from harness.include.include_traversal_context import IncludeTraversalContext
from harness.include.include_traversing import IncludeTraversing
from harness.include.workflow_include_runtime import WorkflowIncludeRuntime
from harness.path.path_canonicalizing import PathCanonicalizing
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode
from harness.workflow.workflow_presentation_mode import WorkflowPresentationMode

"""
solid-name: IncludeResolver
solid-category: service
solid-spec: [SPEC-027, SPEC-035]
solid-description: Coordinates recursive expansion of workflow includes and inline groups.
"""


class IncludeResolver(IncludeResolving):
    def __init__(
        self,
        path_canonicalizer: PathCanonicalizing,
        traverser: IncludeTraversing,
        ancestry: DelegationAncestry | None = None,
    ) -> None:
        self._path_canonicalizer = path_canonicalizer
        self._traverser = traverser
        self._ancestry = ancestry

    def resolve(
        self,
        raw_steps: list[dict],
        flow_file_path: str,
        search_paths: list[str] | None = None,
        root_workflow_id: str | None = None,
        execution: WorkflowExecutionMode = WorkflowExecutionMode.GRANULAR,
        presentation: WorkflowPresentationMode = WorkflowPresentationMode.INDIVIDUAL,
    ) -> IncludeResolution:
        root_path = self._path_canonicalizer.canonicalize(flow_file_path)
        target = self._ancestry.active() if self._ancestry is not None else None
        ancestor_identities = (
            [root_path] if target is None else list(target.ancestor_identities)
        )
        ancestor_labels = (
            [root_workflow_id or root_path]
            if target is None
            else list(target.ancestor_labels)
        )
        root_execution = execution
        if target is not None and root_path == target.source_path:
            root_execution = target.execution_override or execution
        return self._traverser.traverse(
            raw_steps,
            search_paths or [],
            IncludeTraversalContext(
                flow_file_path=flow_file_path,
                ancestor_identities=ancestor_identities,
                ancestor_labels=ancestor_labels,
                runtime=WorkflowIncludeRuntime(
                    execution=root_execution,
                    presentation=presentation,
                ),
            ),
        ).with_root_execution(root_execution)
