"""Checks the dependencies that must finish before a parallel group may start."""

from collections.abc import Callable
from typing import Protocol

from harness.include.include_alias_group import IncludeAliasGroup
from harness.models import RunState, StepDef
from harness.step.step_dependency_checking import StepDependencyChecking

"""
solid-name: ParallelGroupPrerequisiteChecking
solid-category: abstraction
solid-spec: [SPEC-081]
solid-description: Contract for checking dependencies that enter a group from outside.
"""


class ParallelGroupPrerequisiteChecking(Protocol):
    def met(
        self,
        groups: list[IncludeAliasGroup],
        steps: list[StepDef],
        state: RunState,
    ) -> bool: ...


"""
solid-name: ParallelGroupPrerequisiteChecker
solid-category: service
solid-spec: [SPEC-081]
solid-description: Checks the normal workflow dependencies that cross into a parallel group.
"""


class ParallelGroupPrerequisiteChecker(ParallelGroupPrerequisiteChecking):
    def __init__(
        self,
        dependencies: StepDependencyChecking,
        with_dependencies: Callable[..., IncludeAliasGroup],
    ) -> None:
        self._dependencies = dependencies
        self._with_dependencies = with_dependencies

    def met(
        self,
        groups: list[IncludeAliasGroup],
        steps: list[StepDef],
        state: RunState,
    ) -> bool:
        membership = {group.alias for group in groups} | {
            step for group in groups for step in group.member_ids
        }
        external = dict.fromkeys(
            dependency
            for member in [*groups, *steps]
            for dependency in member.depends_on
            if dependency not in membership
        )
        return self._dependencies.dependencies_met(
            self._with_dependencies(groups[0], depends_on=list(external)), state
        )
