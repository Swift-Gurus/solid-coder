"""Reads inline scripts passed to shells and eval."""

import re

from hooks.git_hook_gate.shell_script_reading import ShellScriptReading
from hooks.shell_write.shell_command import ShellCommand

_COMMAND_CLUSTER = re.compile(r"-[A-Za-z]*c")

"""
solid-name: ShellScriptReader
solid-category: service
solid-description: Extracts the script text from sh, bash, zsh, or dash -c invocations and from eval arguments.
"""


class ShellScriptReader(ShellScriptReading):
    def __init__(self, shells: frozenset[str]) -> None:
        self._shells = shells

    def read(self, segment: ShellCommand) -> str | None:
        words = segment.arguments
        if segment.executable == "eval" and len(words) > 1:
            return " ".join(words[1:])
        if segment.executable not in self._shells:
            return None
        for index, word in enumerate(words[1:], start=1):
            if _COMMAND_CLUSTER.fullmatch(word):
                return words[index + 1] if index + 1 < len(words) else None
            if not word.startswith("-") or word == "--":
                return None
        return None
