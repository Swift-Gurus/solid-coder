"""Represents one git command visible to hook-bypass rules."""

from dataclasses import dataclass, field

"""
solid-name: GitInvocation
solid-category: model
solid-description: Carries a git command's inline environment, config overrides, subcommand, arguments, and option flags.
"""


@dataclass
class GitInvocation:
    subcommand: str = ""
    environment: dict[str, str] = field(default_factory=dict)
    config_overrides: list[str] = field(default_factory=list)
    arguments: list[str] = field(default_factory=list)
    options: list[str] = field(default_factory=list)
