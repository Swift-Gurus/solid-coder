"""Handles the apple-build detect subcommand."""

from apple_build_command import AppleBuildCommand
from apple_build_command_handling import AppleBuildCommandHandling
from apple_build_exit_status import AppleBuildExitStatus
from apple_build_outcome import AppleBuildOutcome
from apple_build_system_detecting import AppleBuildSystemDetecting

"""
solid-name: AppleBuildDetectHandler
solid-category: service
solid-description: Reports the detected build system and project root for the detect subcommand.
"""


class AppleBuildDetectHandler(AppleBuildCommandHandling):
    def __init__(self, detector: AppleBuildSystemDetecting) -> None:
        self._detector = detector

    def handle(self, command: AppleBuildCommand) -> AppleBuildOutcome:
        return AppleBuildOutcome(
            self._detector.describe(command.project_path), AppleBuildExitStatus.PASSED
        )
