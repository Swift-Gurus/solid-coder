"""Handles the apple-build build subcommand."""

from apple_build_command import AppleBuildCommand
from apple_build_command_handling import AppleBuildCommandHandling
from apple_build_exit_status import AppleBuildExitStatus
from apple_build_outcome import AppleBuildOutcome
from apple_build_result_classifier import AppleBuildResultClassifier
from apple_build_running import AppleBuildRunning
from apple_build_system_detecting import AppleBuildSystemDetecting

"""
solid-name: AppleBuildBuildHandler
solid-category: service
solid-description: Builds a target for the build subcommand and maps the result to an exit status.
"""


class AppleBuildBuildHandler(AppleBuildCommandHandling):
    def __init__(
        self,
        detector: AppleBuildSystemDetecting,
        runner: AppleBuildRunning,
        classifier: AppleBuildResultClassifier,
    ) -> None:
        self._detector = detector
        self._runner = runner
        self._classifier = classifier

    def handle(self, command: AppleBuildCommand) -> AppleBuildOutcome:
        if self._detector.system(command.project_path) == "unknown":
            return AppleBuildOutcome(
                "apple-build build unsupported: no build system found",
                AppleBuildExitStatus.UNSUPPORTED,
            )
        summary = self._runner.build(
            command.target or "", command.project_path, command.configuration
        )
        return AppleBuildOutcome(summary, self._classifier.classify(summary))
