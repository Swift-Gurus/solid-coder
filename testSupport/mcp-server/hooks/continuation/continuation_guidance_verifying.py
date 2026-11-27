"""Defines an independent continuation verification capability."""

from typing import Protocol

"""
solid-name: ContinuationGuidanceVerifying
solid-category: abstraction
solid-description: Contract for independent continuation-guidance verification.
"""


class ContinuationGuidanceVerifying(Protocol):
    def verify(self) -> None: ...
