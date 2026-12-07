"""Defines handling of one apple-build subcommand."""

from typing import Protocol

from apple_build_command import AppleBuildCommand
from apple_build_outcome import AppleBuildOutcome

"""
solid-name: AppleBuildCommandHandling
solid-category: abstraction
solid-description: Contract for executing one parsed apple-build command and returning its outcome.
"""


class AppleBuildCommandHandling(Protocol):
    def handle(self, command: AppleBuildCommand) -> AppleBuildOutcome: ...
