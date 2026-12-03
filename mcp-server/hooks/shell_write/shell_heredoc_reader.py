"""Reads a shell here-document up to its delimiter."""

from typing import Protocol

"""
solid-name: ShellHeredocReading
solid-category: abstraction
solid-description: Contract for locating the body and end of a shell here-document.
"""


class ShellHeredocReading(Protocol):
    def read(
        self, source: str, start: int, delimiter: str, strip_tabs: bool
    ) -> tuple[str, int]: ...


"""
solid-name: ShellHeredocReader
solid-category: utility
solid-description: Reads inline shell input and identifies where shell command scanning resumes.
"""


class ShellHeredocReader:
    def read(
        self, source: str, start: int, delimiter: str, strip_tabs: bool
    ) -> tuple[str, int]:
        position = start
        for line in source[start:].splitlines(keepends=True):
            line_start = position
            position += len(line)
            candidate = line.rstrip("\n")
            if (candidate.lstrip("\t") if strip_tabs else candidate) == delimiter:
                return source[start:line_start], position
        return source[start:], position
