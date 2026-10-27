"""Preserves child-local conditions while rebasing nested workflow groups."""

from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.include_group_runtime import IncludeGroupRuntime
from harness.include.include_group_runtime_rebasing import IncludeGroupRuntimeRebasing
from harness.include.included_workflow_instance import IncludedWorkflowInstance
from harness.include.included_workflow_step_identity_resolving import (
    IncludedWorkflowStepIdentityResolving,
)
from harness.models import StepDef
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping

"""
solid-name: ConditionScopedIncludeGroupRuntimeRebaser
solid-category: service
solid-description: Preserves child-local condition references when a nested include group is rebased beneath its parent runtime instance.
"""


class ConditionScopedIncludeGroupRuntimeRebaser(IncludeGroupRuntimeRebasing):
    def __init__(
        self,
        rebaser: IncludeGroupRuntimeRebasing,
        identity_resolver: IncludedWorkflowStepIdentityResolving,
        condition_references: StepReferenceExpressionMapping,
    ) -> None:
        self._rebaser = rebaser
        self._identity_resolver = identity_resolver
        self._condition_references = condition_references

    def rebase(
        self,
        group: IncludeAliasGroup,
        templates: list[StepDef],
        owner_group: IncludeAliasGroup,
        owner_instance: IncludedWorkflowInstance,
    ) -> IncludeGroupRuntime:
        runtime = self._rebaser.rebase(group, templates, owner_group, owner_instance)
        identities = {
            template.id: self._identity_resolver.resolve(
                template.id, group.alias, runtime.group.alias
            ).local_step_id
            for template in templates
        }
        return runtime.map_condition_references(self._condition_references, identities)
