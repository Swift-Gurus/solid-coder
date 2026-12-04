"""Provides project-local run paths for delegation owners and children."""

import re

from harness.delegation.delegation_run_paths import DelegationRunPaths

"""
solid-name: DelegationRunPathsFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides safe project-local delegation owner and child paths.
"""


class DelegationRunPathsFactory:
    def make(self) -> DelegationRunPaths:
        identifiers = re.compile(r"[0-9a-f]{32}")
        return DelegationRunPaths(
            lambda identifier: identifiers.fullmatch(identifier) is not None
        )
