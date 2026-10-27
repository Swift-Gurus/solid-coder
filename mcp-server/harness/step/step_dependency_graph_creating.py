"""Defines creation of workflow-step dependency graphs."""

from typing import Protocol

from harness.graph.directed_graph import DirectedGraph
from harness.include.include_alias_group import IncludeAliasGroup
from harness.step.graph_step_field_reading import GraphStepFieldReading

"""
solid-name: StepDependencyGraphCreating
solid-category: abstraction
solid-spec: [SPEC-027]
solid-description: Contract for creating a typed dependency graph from workflow steps and include groups.
"""


class StepDependencyGraphCreating(Protocol):
    def create(
        self,
        steps: list[GraphStepFieldReading],
        alias_groups: list[IncludeAliasGroup],
    ) -> DirectedGraph: ...
