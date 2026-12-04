"""Carries readiness and publication facts for a delegation attempt."""

from dataclasses import dataclass

"""
solid-name: DelegationAttemptDisposition
solid-category: model
solid-spec: [SPEC-080]
solid-description: Represents completion, publication, outstanding work, and exhausted attempts.
"""


@dataclass(frozen=True)
class DelegationAttemptDisposition:
    completed: bool
    accepted: bool
    outstanding: bool
    exhausted: bool
