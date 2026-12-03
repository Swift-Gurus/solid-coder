"""Represents the shell command parts visible to file-write rules."""

from dataclasses import dataclass, field

"""
solid-name: ShellCommand
solid-category: model
solid-description: Carries a command's arguments, file destinations, and inline input.
"""


@dataclass
class ShellCommand:
    arguments: list[str] = field(default_factory=list)
    output_paths: list[str] = field(default_factory=list)
    heredoc: str | None = None

    @property
    def executable(self) -> str:
        return self.arguments[0].rpartition("/")[2] if self.arguments else ""
