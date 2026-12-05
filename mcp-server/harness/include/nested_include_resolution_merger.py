"""Merges qualified nested includes into aggregate resolutions."""

from dataclasses import replace

from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.include_group_dynamic_checking import IncludeGroupDynamicChecking
from harness.include.include_resolution import IncludeResolution
from harness.include.include_source import IncludeSource
from harness.include.nested_include_child_group_transforming import (
    NestedIncludeChildGroupTransforming,
)
from harness.include.nested_include_resolution_merging import (
    NestedIncludeResolutionMerging,
)
from harness.validation.ordered_string_collecting import OrderedStringCollecting
from harness.workflow.workflow_execution_mode import WorkflowExecutionMode

"""
solid-name: NestedIncludeResolutionMerger
solid-category: service
solid-spec: [SPEC-027, SPEC-035, SPEC-045]
solid-description: Merges a qualified nested include into an aggregate resolution.
"""


class NestedIncludeResolutionMerger(NestedIncludeResolutionMerging):
    def __init__(
        self,
        ordered_strings: OrderedStringCollecting,
        dynamic_group_checker: IncludeGroupDynamicChecking,
        child_group_transformer: NestedIncludeChildGroupTransforming,
    ) -> None:
        self._ordered_strings = ordered_strings
        self._dynamic_group_checker = dynamic_group_checker
        self._child_group_transformer = child_group_transformer

    def merge(
        self,
        resolution: IncludeResolution,
        source: IncludeSource,
        nested: IncludeResolution,
    ) -> IncludeResolution:
        transparent_aliases = {
            group.alias
            for group in nested.alias_groups
            if group.owner_alias is None
            and not self._dynamic_group_checker.is_dynamic(group)
        }
        rule_fragment_aliases = {
            group.alias
            for group in nested.alias_groups
            if source.rule_workflow is not None
            and group.owner_alias is None
            and not (
                group.depends_on
                or group.for_each is not None
                or group.input_bindings
                or group.condition is not None
                or group.delegation is not None
                or group.rule_workflow is not None
                or group.outputs
                or group.execution_declared
                or group.presentation_declared
                or group.parallel_boundary
            )
        }
        transparent_aliases.update(rule_fragment_aliases)
        owned_groups = [
            self._child_group_transformer.transform(
                group,
                source,
                transparent_aliases,
                nested.alias_groups,
            )
            for group in nested.alias_groups
            if group.alias not in rule_fragment_aliases
        ]
        owned_member_ids = {
            member_id for group in owned_groups for member_id in group.member_ids
        }
        parallel_policy = (
            source.source_path is None
            and source.runtime.execution is WorkflowExecutionMode.PARALLEL
        )
        if source.runtime.parallel_boundary:
            owned_groups = [
                replace(
                    group, parallel_ancestors=[source.alias, *group.parallel_ancestors]
                )
                for group in owned_groups
            ]
        source_group = IncludeAliasGroup(
            alias=source.alias,
            member_ids=[
                step["id"]
                for step in nested.steps
                if step["id"] not in owned_member_ids
            ],
            member_aliases=[
                member
                for group in nested.alias_groups
                if group.owner_alias is None
                for member in (
                    [group.alias]
                    if group.delegation is not None
                    else group.member_aliases
                )
            ],
            delegation=source.delegation,
            depends_on=source.runtime.depends_on,
            for_each=source.runtime.for_each,
            input_bindings=source.runtime.input_bindings,
            condition=source.runtime.condition,
            rule_workflow=source.rule_workflow if source.delegation is None else None,
            outputs=source.outputs,
            execution=WorkflowExecutionMode.GRANULAR
            if parallel_policy
            else source.runtime.execution,
            presentation=source.runtime.presentation,
            execution_declared=source.runtime.execution_declared
            and not parallel_policy,
            presentation_declared=source.runtime.presentation_declared,
            parallel_boundary=source.runtime.parallel_boundary,
        )
        alias_groups = [
            group for group in resolution.alias_groups if group.alias != source.alias
        ]
        alias_groups.extend([source_group, *owned_groups])
        source_paths = [source.source_path] if source.source_path else []
        workflow_ids = [source.workflow_id] if source.workflow_id else []
        return IncludeResolution(
            steps=[*resolution.steps, *nested.steps],
            alias_groups=alias_groups,
            include_chain=self._ordered_strings.collect(
                [resolution.include_chain, nested.include_chain]
            ),
            sources=self._ordered_strings.collect(
                [resolution.sources, source_paths, nested.sources]
            ),
            workflow_ids=self._ordered_strings.collect(
                [resolution.workflow_ids, workflow_ids, nested.workflow_ids]
            ),
        )
