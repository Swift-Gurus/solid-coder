"""Parses shell environment assignment words."""

import re

_ASSIGNMENT = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)=(.*)", re.DOTALL)

"""
solid-name: EnvironmentAssignment
solid-category: service
solid-description: Splits a NAME=value shell word into its name and value, or reports that it is not an assignment.
"""


class EnvironmentAssignment:
    def parse(self, word: str) -> tuple[str, str] | None:
        match = _ASSIGNMENT.fullmatch(word)
        return (match[1], match[2]) if match else None
