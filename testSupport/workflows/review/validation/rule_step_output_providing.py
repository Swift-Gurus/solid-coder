"""Defines the fake model reply for a ready rule step."""

from typing import Protocol

"""
solid-name: RuleStepOutputProviding
solid-category: abstraction
solid-spec: [SPEC-083]
solid-description: Contract for producing the fake model reply that answers one ready rule workflow step.
"""


class RuleStepOutputProviding(Protocol):
    def output_for(self, step_id: str, is_exception: bool) -> dict[str, object]: ...
