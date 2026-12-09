"""Defines loading of a bundled rule workflow definition."""

from typing import Any, Protocol

"""
solid-name: RuleWorkflowLoading
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for loading the typed definition of a bundled rule workflow from its identifier.
"""


class RuleWorkflowLoading(Protocol):
    def load(self, workflow_id: str) -> Any: ...
