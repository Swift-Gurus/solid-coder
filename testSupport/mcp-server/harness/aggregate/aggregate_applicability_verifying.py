from typing import Protocol

"""
solid-name: AggregateApplicabilityVerifying
solid-category: abstraction
solid-description: Contract for verifying aggregate workflow applicability assignments.
"""


class AggregateApplicabilityVerifying(Protocol):
    def verify_applicability(self) -> None: ...
