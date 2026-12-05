"""Qualifies one nested include group under its owning alias."""

from dataclasses import replace

from harness.identity.nested_identity_qualifying import NestedIdentityQualifying
from harness.include.include_alias_group import IncludeAliasGroup
from harness.include.include_alias_group_qualifying import IncludeAliasGroupQualifying
from harness.rule.combined_rule_presentation import CombinedRulePresentation

"""
solid-name: NestedIncludeAliasGroupQualifier
solid-category: service
solid-spec: [SPEC-035, SPEC-037]
solid-description: Prefixes nested group identities and typed local references while preserving external references.
"""


class NestedIncludeAliasGroupQualifier(IncludeAliasGroupQualifying):
    def __init__(
        self,
        identity: NestedIdentityQualifying,
    ) -> None:
        self._identity = identity

    def qualify(
        self,
        alias: str,
        group: IncludeAliasGroup,
        local_dependency_ids: set[str],
    ) -> IncludeAliasGroup:
        return replace(
            group,
            alias=f"{alias}.{group.alias}",
            owner_alias=(
                f"{alias}.{group.owner_alias}"
                if group.owner_alias is not None
                else None
            ),
            member_ids=[f"{alias}.{member}" for member in group.member_ids],
            member_aliases=[f"{alias}.{member}" for member in group.member_aliases],
            parallel_ancestors=[
                f"{alias}.{ancestor}" for ancestor in group.parallel_ancestors
            ],
            depends_on=[
                self._identity.qualify(
                    alias,
                    dependency,
                    local_dependency_ids,
                )
                for dependency in group.depends_on
            ],
            combined_presentation=(
                CombinedRulePresentation(
                    group_alias=(f"{alias}.{group.combined_presentation.group_alias}"),
                    rule_alias=group.combined_presentation.rule_alias,
                )
                if group.combined_presentation is not None
                else None
            ),
        )
