"""Separates git option flags from option values and positionals."""

from collections.abc import Mapping

"""
solid-name: GitOptionReader
solid-category: service
solid-description: Returns the option flags of git subcommand arguments, skipping the values that options consume.
"""


class GitOptionReader:
    def __init__(
        self,
        long_value_options: Mapping[str, frozenset[str]],
        short_value_letters: Mapping[str, frozenset[str]],
    ) -> None:
        self._long = long_value_options
        self._short = short_value_letters

    def read(self, subcommand: str, arguments: list[str]) -> list[str]:
        options: list[str] = []
        pending_value = False
        for argument in arguments:
            if pending_value:
                pending_value = False
            elif argument.startswith("--"):
                options.append(argument)
                name, has_value, _ = argument.partition("=")
                pending_value = not has_value and name in self._long.get(
                    subcommand, frozenset()
                )
            elif argument.startswith("-") and len(argument) > 1:
                options.append(argument)
                pending_value = self._cluster_awaits_value(subcommand, argument)
        return options

    def _cluster_awaits_value(self, subcommand: str, cluster: str) -> bool:
        letters = self._short.get(subcommand, frozenset())
        for index, letter in enumerate(cluster[1:], start=1):
            if letter in letters:
                return index == len(cluster) - 1
        return False
