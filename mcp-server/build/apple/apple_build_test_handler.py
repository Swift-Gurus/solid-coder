"""Handles the apple-build test subcommand."""

from apple_build_command import AppleBuildCommand
from apple_build_command_handling import AppleBuildCommandHandling
from apple_build_exit_status import AppleBuildExitStatus
from apple_build_outcome import AppleBuildOutcome
from apple_build_result_classifier import AppleBuildResultClassifier
from apple_build_running import AppleBuildRunning
from apple_build_system_detecting import AppleBuildSystemDetecting

"""
solid-name: AppleBuildTestHandler
solid-category: service
solid-description: Runs tests for the test subcommand, rejecting unsupported systems and missing schemes before delegating.
"""

_UNSUPPORTED_SYSTEMS = ("swift", "unknown")
_SCHEME_REQUIRED_SYSTEMS = ("xcode-ws", "xcode-proj")


class AppleBuildTestHandler(AppleBuildCommandHandling):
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
        system = self._detector.system(command.project_path)
        if system in _UNSUPPORTED_SYSTEMS:
            return AppleBuildOutcome(
                f"apple-build test unsupported for build system: {system}",
                AppleBuildExitStatus.UNSUPPORTED,
            )
        if system in _SCHEME_REQUIRED_SYSTEMS and not command.target:
            return AppleBuildOutcome(
                "xcodebuild needs a scheme: pass --target or set SWIFT_TEST_SCHEME",
                AppleBuildExitStatus.USAGE,
            )
        summary = self._runner.test(
            command.target or "", command.project_path, command.skip_ui_tests
        )
        return AppleBuildOutcome(summary, self._classifier.classify(summary))
