"""Command-line entry for apple-build, for non-LLM callers such as git hooks and mise tasks."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import server
from apple_build_application import AppleBuildApplication
from apple_build_build_handler import AppleBuildBuildHandler
from apple_build_command_parser import AppleBuildCommandParser
from apple_build_detect_handler import AppleBuildDetectHandler
from apple_build_result_classifier import AppleBuildResultClassifier
from apple_build_server_detector import AppleBuildServerDetector
from apple_build_server_runner import AppleBuildServerRunner
from apple_build_test_handler import AppleBuildTestHandler
from process.system_process_exit import SystemProcessExit
from stdio.outgoing.stdout_writer import StdoutWriter


def build_application() -> AppleBuildApplication:
    detector = AppleBuildServerDetector(server)
    runner = AppleBuildServerRunner(server)
    classifier = AppleBuildResultClassifier()
    return AppleBuildApplication(
        parser=AppleBuildCommandParser("apple-build"),
        handlers={
            "detect": AppleBuildDetectHandler(detector),
            "build": AppleBuildBuildHandler(detector, runner, classifier),
            "test": AppleBuildTestHandler(detector, runner, classifier),
        },
        output=StdoutWriter(),
        process=SystemProcessExit(),
    )


def main() -> None:
    build_application().run(sys.argv[1:])


if __name__ == "__main__":
    main()
