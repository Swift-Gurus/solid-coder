"""Reads git invocations from scanned shell commands."""

from hooks.git_hook_gate.environment_assignment import EnvironmentAssignment
from hooks.git_hook_gate.git_invocation import GitInvocation
from hooks.git_hook_gate.git_invocation_reading import GitInvocationReading
from hooks.git_hook_gate.git_option_reader import GitOptionReader
from hooks.shell_write.shell_command import ShellCommand

_ENV_VALUE_OPTIONS = frozenset(
    {"-u", "--unset", "-C", "--chdir", "-S", "--split-string"}
)

"""
solid-name: GitInvocationReader
solid-category: service
solid-description: Reads inline environment, global git options, the subcommand, and its option flags from a shell command.
"""


class GitInvocationReader(GitInvocationReading):
    def __init__(
        self,
        options: GitOptionReader,
        assignments: EnvironmentAssignment,
        global_value_options: frozenset[str],
    ) -> None:
        self._options = options
        self._assignments = assignments
        self._global_value_options = global_value_options

    def read(self, command: ShellCommand) -> GitInvocation | None:
        invocation = GitInvocation()
        words = command.arguments
        index = self._read_prefix(words, invocation.environment)
        if index >= len(words) or words[index].rpartition("/")[2] != "git":
            return None
        index = self._read_global_options(words, index + 1, invocation)
        if index < len(words):
            invocation.subcommand = words[index]
            invocation.arguments = words[index + 1 :]
            invocation.options = self._options.read(
                invocation.subcommand, invocation.arguments
            )
        return invocation

    def _read_prefix(self, words: list[str], environment: dict[str, str]) -> int:
        index = 0
        env_seen = False
        while index < len(words):
            word = words[index]
            assignment = self._assignments.parse(word)
            if assignment:
                environment[assignment[0]] = assignment[1]
            elif word.rpartition("/")[2] == "env":
                env_seen = True
            elif env_seen and word.startswith("-"):
                index += 1 if word in _ENV_VALUE_OPTIONS else 0
            else:
                break
            index += 1
        return index

    def _read_global_options(
        self, words: list[str], index: int, invocation: GitInvocation
    ) -> int:
        while index < len(words) and words[index].startswith("-"):
            word = words[index]
            if word == "-c" and index + 1 < len(words):
                invocation.config_overrides.append(words[index + 1])
                index += 1
            elif word.startswith("--config-env="):
                invocation.config_overrides.append(word.partition("=")[2])
            elif word in self._global_value_options:
                index += 1
            index += 1
        return index
