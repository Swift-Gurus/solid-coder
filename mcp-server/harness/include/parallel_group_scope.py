"""Defines the runtime membership of an active parallel workflow group."""

from dataclasses import dataclass

"""
solid-name: ParallelGroupScope
solid-category: model
solid-spec: [SPEC-081]
solid-description: Identifies the model, automatic, and delegated work belonging to one resolved parallel boundary.
"""


@dataclass(frozen=True)
class ParallelGroupScope:
    alias: str
    step_ids: frozenset[str]
    delegation_aliases: frozenset[str]
