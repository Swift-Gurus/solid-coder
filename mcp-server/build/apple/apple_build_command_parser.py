"""Parses apple-build command-line arguments with argparse."""

import argparse

from apple_build_command import AppleBuildCommand
from apple_build_command_parsing import AppleBuildCommandParsing

"""
solid-name: AppleBuildCommandParser
solid-category: boundary-adapter
solid-description: Parses detect, build, and test subcommands and their options into an AppleBuildCommand.
"""


class AppleBuildCommandParser(AppleBuildCommandParsing):
    def __init__(self, program: str) -> None:
        self._program = program

    def parse(self, arguments: list[str]) -> AppleBuildCommand:
        namespace = self._parser().parse_args(arguments)
        return AppleBuildCommand(
            name=namespace.command,
            target=getattr(namespace, "target", None),
            project_path=namespace.project_path,
            configuration=getattr(namespace, "configuration", "Debug"),
            skip_ui_tests=getattr(namespace, "skip_ui_tests", False),
        )

    def _parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(prog=self._program)
        commands = parser.add_subparsers(dest="command", required=True)
        for name in ("detect", "build", "test"):
            command = commands.add_parser(name)
            command.add_argument("--project-path", default=None)
            if name == "build":
                command.add_argument("--target", required=True)
                command.add_argument(
                    "--configuration", choices=["Debug", "Release"], default="Debug"
                )
            if name == "test":
                command.add_argument("--target", default=None)
                command.add_argument("--skip-ui-tests", action="store_true")
        return parser
