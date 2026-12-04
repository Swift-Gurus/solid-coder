"""Extracts shell words, output targets, and here-document input."""

import re
from collections.abc import Callable, Iterator
from typing import Protocol

from hooks.shell_write.shell_command import ShellCommand
from hooks.shell_write.shell_heredoc_reader import ShellHeredocReading

_WORD = r"""(?:[^\s'"\\<>;&|()]|'[^']*'|"(?:\\.|[^"\\])*"|\\[^\n])+"""
SHELL_TOKENS = re.compile(
    r"(?P<continuation>\\\n)"
    rf"|(?P<heredoc><<(?!<)(?P<strip_tabs>-)?[ \t]*(?P<delimiter>{_WORD}))"
    rf"|(?P<redirect>(?:&>>?|[0-9]*(?:>>|>\||>&|<>|>))[ \t]*(?P<target>{_WORD}))"
    rf"|(?P<input>[0-9]*(?:<<<|<&|<)[ \t]*{_WORD})"
    r"|(?P<comment>#[^\n]*)"
    rf"|(?P<word>{_WORD})"
    r"|(?P<boundary>[;\n|&()])"
)

"""
solid-name: ShellCommandScanning
solid-category: abstraction
solid-description: Contract for extracting individual commands and their input and output operands from shell text.
"""


class ShellCommandScanning(Protocol):
    def scan(self, source: str) -> Iterator[ShellCommand]: ...


"""
solid-name: ShellCommandScanner
solid-category: utility
solid-description: Extracts command arguments, redirect destinations, and here-document bodies from shell text.
"""


class ShellCommandScanner:
    def __init__(
        self,
        token_search: Callable[[str, int], re.Match[str] | None],
        unquote: Callable[[str], str],
        heredoc_reader: ShellHeredocReading,
    ) -> None:
        self._token_search = token_search
        self._unquote = unquote
        self._heredoc_reader = heredoc_reader

    def scan(self, source: str) -> Iterator[ShellCommand]:
        commands = [ShellCommand()]
        heredocs: list[tuple[str, bool, ShellCommand]] = []
        position = 0
        while token := self._token_search(source, position):
            position = token.end()
            command = commands[-1]
            match token.lastgroup:
                case "word":
                    command.arguments.append(self._unquote(token.group()))
                case "redirect":
                    command.output_paths.append(self._unquote(token["target"]))
                case "heredoc":
                    delimiter = self._unquote(token["delimiter"])
                    heredocs.append((delimiter, bool(token["strip_tabs"]), command))
                case "boundary":
                    if token.group() == "\n":
                        for delimiter, strip_tabs, pending in heredocs:
                            pending.heredoc, position = self._heredoc_reader.read(
                                source, position, delimiter, strip_tabs
                            )
                        yield from commands
                        commands.clear()
                        heredocs.clear()
                    commands.append(ShellCommand())
        yield from commands
