"""Defines assembly of a complete dynamic workflow materialization."""

from typing import Protocol

from harness.include.dynamic_include_group_hierarchy import DynamicIncludeGroupHierarchy
from harness.include.include_group_tree_materialization import (
    IncludeGroupTreeMaterialization,
)
from harness.workflow.dynamic_workflow_materialization import (
    DynamicWorkflowMaterialization,
)

"""
solid-name: DynamicWorkflowMaterializationBuilding
solid-category: abstraction
solid-spec: [SPEC-037]
solid-description: Contract for combining materialized include-group trees into one dynamic workflow result.
"""


class DynamicWorkflowMaterializationBuilding(Protocol):
    def build(
        self,
        hierarchy: DynamicIncludeGroupHierarchy,
        trees: list[IncludeGroupTreeMaterialization],
    ) -> DynamicWorkflowMaterialization: ...
