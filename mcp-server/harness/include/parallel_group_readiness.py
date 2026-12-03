"""Describes what parallel boundaries currently permit to advance."""

from dataclasses import dataclass

from harness.include.parallel_group_scope import ParallelGroupScope

"""
solid-name: ParallelGroupReadiness
solid-category: model
solid-spec: [SPEC-081]
solid-description: Carries the active scope and the work withheld by unmet prerequisites.
"""


@dataclass(frozen=True)
class ParallelGroupReadiness:
    active: ParallelGroupScope | None = None
    entered: bool = False
    withheld_steps: frozenset[str] = frozenset()
    withheld_delegations: frozenset[str] = frozenset()
