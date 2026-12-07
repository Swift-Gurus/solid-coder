"""Coordinates one apple-build command-line invocation."""

from apple_build_command_handling import AppleBuildCommandHandling
from apple_build_command_parsing import AppleBuildCommandParsing
from cli.gateway_output_writing import GatewayOutputWriting
from process.process_exiting import ProcessExiting

"""
solid-name: AppleBuildApplication
solid-category: service
solid-description: Parses arguments, dispatches to the matching command handler, prints the summary, and exits with its status.
"""


class AppleBuildApplication:
    def __init__(
        self,
        parser: AppleBuildCommandParsing,
        handlers: dict[str, AppleBuildCommandHandling],
        output: GatewayOutputWriting,
        process: ProcessExiting,
    ) -> None:
        self._parser = parser
        self._handlers = handlers
        self._output = output
        self._process = process

    def run(self, arguments: list[str]) -> None:
        command = self._parser.parse(arguments)
        outcome = self._handlers[command.name].handle(command)
        self._output.write_result(outcome.message)
        self._process.exit(int(outcome.status))
