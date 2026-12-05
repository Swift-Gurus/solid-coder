"""Builds the initial native frontier integration case."""

from pathlib import Path

from parallel_delegation.initial_native_frontier_configuration import (
    InitialNativeFrontierConfiguration,
)
from parallel_delegation.initial_native_frontier_fixture import (
    InitialNativeFrontierFixture,
)
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)

"""
solid-name: InitialNativeFrontierFixtureFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Builds a configured native client for checking workflow initialization and first-frontier rendering.
"""


class InitialNativeFrontierFixtureFactory:
    def make(
        self, project: Path, *, plain: bool, parallel: bool = False
    ) -> InitialNativeFrontierFixture:
        case = LinkedDelegationCaseFactory().make(project, isolated=True)
        InitialNativeFrontierConfiguration().write(
            project, plain=plain, parallel=parallel
        )
        return InitialNativeFrontierFixture(case.parent)
