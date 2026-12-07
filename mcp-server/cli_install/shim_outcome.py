"""Holds the result of one shim command."""

from dataclasses import dataclass, field

"""
solid-name: ShimOutcome
solid-category: model
solid-description: Pairs the exit status of a shim command with the stdout lines it should print.
"""


@dataclass(frozen=True)
class ShimOutcome:
    status: int
    lines: list[str] = field(default_factory=list)
