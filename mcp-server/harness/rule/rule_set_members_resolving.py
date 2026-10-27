"""Defines planning of typed members for an all-rules include."""

from typing import Protocol

from harness.include.workflow_include_runtime import WorkflowIncludeRuntime
from harness.rule.rule_set_member_include import RuleSetMemberInclude

"""
solid-name: RuleSetMembersResolving
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for resolving ordered catalog rules into typed rule-set members.
"""


class RuleSetMembersResolving(Protocol):
    def resolve(
        self,
        search_paths: list[str],
        runtime: WorkflowIncludeRuntime,
    ) -> list[RuleSetMemberInclude]: ...
