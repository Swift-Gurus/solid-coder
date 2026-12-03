"""Describes the persisted lifecycle closure of a delegation owner."""

from dataclasses import dataclass

"""
solid-name: DelegationOwnerClosure
solid-category: model
solid-spec: [SPEC-080]
solid-description: Carries the terminal status and cause that fence further admissions by a workflow run.
"""


@dataclass(frozen=True)
class DelegationOwnerClosure:
    status: str
    reason: str
