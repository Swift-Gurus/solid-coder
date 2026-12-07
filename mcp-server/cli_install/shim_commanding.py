"""Defines one runnable shim command."""

from typing import Protocol

from shim_outcome import ShimOutcome

"""
solid-name: ShimCommanding
solid-category: abstraction
solid-description: Contract for a command that manages the solid-coder-build shim and reports an outcome.
"""


class ShimCommanding(Protocol):
    def run(self) -> ShimOutcome: ...
