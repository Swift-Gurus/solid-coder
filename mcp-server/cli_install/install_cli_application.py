"""Coordinates one install-cli invocation."""

from cli.gateway_output_writing import GatewayOutputWriting
from install_cli_command_parser import InstallCliCommandParser
from process.process_exiting import ProcessExiting
from shim_commanding import ShimCommanding

"""
solid-name: InstallCliApplication
solid-category: service
solid-description: Parses the subcommand, runs the matching shim command, prints its lines, and exits with its status.
"""


class InstallCliApplication:
    def __init__(
        self,
        parser: InstallCliCommandParser,
        commands: dict[str, ShimCommanding],
        output: GatewayOutputWriting,
        process: ProcessExiting,
    ) -> None:
        self._parser = parser
        self._commands = commands
        self._output = output
        self._process = process

    def run(self, arguments: list[str]) -> None:
        outcome = self._commands[self._parser.parse(arguments)].run()
        for line in outcome.lines:
            self._output.write_result(line)
        self._process.exit(outcome.status)
