"""Records commands and replays canned results for CommandRunning."""

from eval_prepare.command_result import CommandResult


class FakeCommandRunner:
    def __init__(self, results: list[CommandResult] | None = None) -> None:
        self.results = list(results or [])
        self.calls: list[list[str]] = []
        self.inputs: list[str | None] = []

    def run(self, arguments, working_directory=None, standard_input=None, timeout=None):
        self.calls.append(list(arguments))
        self.inputs.append(standard_input)
        return self.results.pop(0) if self.results else CommandResult(0, "", "")
