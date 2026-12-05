"""Selects include groups requiring runtime materialization."""

from harness.include.dynamic_include_alias_groups_selecting import (
    DynamicIncludeAliasGroupsSelecting,
)
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.include_group_dynamic_checking import IncludeGroupDynamicChecking

"""
solid-name: DynamicIncludeAliasGroupsSelector
solid-category: service
solid-spec: [SPEC-035, SPEC-037]
solid-description: Retains authored parallel boundaries and groups requiring runtime work.
"""


class DynamicIncludeAliasGroupsSelector(DynamicIncludeAliasGroupsSelecting):
    def __init__(
        self,
        dynamic_checker: IncludeGroupDynamicChecking,
    ) -> None:
        self._dynamic_checker = dynamic_checker

    def select(
        self,
        groups: list[IncludeAliasGroup],
    ) -> list[IncludeAliasGroup]:
        return [
            group
            for group in groups
            if group.parallel_boundary or self._dynamic_checker.is_dynamic(group)
        ]
