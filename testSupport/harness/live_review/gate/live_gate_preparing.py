"""Defines live gate preparation."""

from typing import Protocol

"""
solid-name: LiveGatePreparing
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for preparing a live review case.
"""


class LiveGatePreparing(Protocol):
    def prepare(self) -> None: ...
