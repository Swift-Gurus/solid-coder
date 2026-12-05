"""Combines materialized include-group trees into one workflow result."""

from harness.include.dynamic_include_group_hierarchy import DynamicIncludeGroupHierarchy
from harness.include.include_group_tree_materialization import (
    IncludeGroupTreeMaterialization,
)
from harness.workflow.dynamic_workflow_materialization import (
    DynamicWorkflowMaterialization,
)
from harness.workflow.dynamic_workflow_materialization_building import (
    DynamicWorkflowMaterializationBuilding,
)

"""
solid-name: DynamicWorkflowMaterializationBuilder
solid-category: service
solid-spec: [SPEC-037]
solid-description: Combines ordered dynamic include-group tree results and authored membership identities.
"""


class DynamicWorkflowMaterializationBuilder(DynamicWorkflowMaterializationBuilding):
    def build(
        self,
        hierarchy: DynamicIncludeGroupHierarchy,
        trees: list[IncludeGroupTreeMaterialization],
    ) -> DynamicWorkflowMaterialization:
        return DynamicWorkflowMaterialization(
            steps=[step for tree in trees for step in tree.steps],
            invocations=[
                invocation for tree in trees for invocation in tree.invocations
            ],
            groups=[group for tree in trees for group in tree.groups],
            blocked_groups=[group for tree in trees for group in tree.blocked_groups],
            authored_group_aliases={group.alias for group in hierarchy.groups},
            authored_member_ids={
                member_id
                for group in hierarchy.groups
                for member_id in group.member_ids
            },
        )
