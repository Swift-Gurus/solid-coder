"""Holds the result of one apple-build command."""

from dataclasses import dataclass

from apple_build_exit_status import AppleBuildExitStatus

"""
solid-name: AppleBuildOutcome
solid-category: model
solid-description: Pairs the message to print with the exit status of an apple-build command.
"""


@dataclass(frozen=True)
class AppleBuildOutcome:
    message: str
    status: AppleBuildExitStatus
