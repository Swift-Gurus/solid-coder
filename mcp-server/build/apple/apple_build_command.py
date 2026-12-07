"""Holds one parsed apple-build command-line request."""

from dataclasses import dataclass

"""
solid-name: AppleBuildCommand
solid-category: model
solid-description: Carries the subcommand name and options parsed from the apple-build command line.
"""


@dataclass(frozen=True)
class AppleBuildCommand:
    name: str
    target: str | None = None
    project_path: str | None = None
    configuration: str = "Debug"
    skip_ui_tests: bool = False
