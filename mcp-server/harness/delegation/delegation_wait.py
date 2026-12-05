"""Describes outstanding delegations for a parent with no ready work."""

from dataclasses import dataclass

"""
solid-name: DelegationWait
solid-category: model
solid-spec: [SPEC-080]
solid-description: Reports how many child assignments are outstanding and when to poll for progress.
"""


@dataclass(frozen=True)
class DelegationWait:
    outstanding: int
    retry_after_seconds: float = 1.0
    parallel: bool = False
