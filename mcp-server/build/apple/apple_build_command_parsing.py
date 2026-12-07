"""Defines parsing of apple-build command-line arguments."""

from typing import Protocol

from apple_build_command import AppleBuildCommand

"""
solid-name: AppleBuildCommandParsing
solid-category: abstraction
solid-description: Contract for turning command-line arguments into an apple-build command.
"""


class AppleBuildCommandParsing(Protocol):
    def parse(self, arguments: list[str]) -> AppleBuildCommand: ...
