"""Parses the install-cli command line."""

import argparse

"""
solid-name: InstallCliCommandParser
solid-category: boundary-adapter
solid-description: Parses the install or refresh subcommand name from the install-cli arguments.
"""


class InstallCliCommandParser:
    def __init__(self, program: str, choices: list[str]) -> None:
        self._program = program
        self._choices = choices

    def parse(self, arguments: list[str]) -> str:
        parser = argparse.ArgumentParser(prog=self._program)
        parser.add_argument("command", choices=self._choices)
        return parser.parse_args(arguments).command
