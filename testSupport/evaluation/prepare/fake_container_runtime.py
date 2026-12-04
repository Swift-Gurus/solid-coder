"""Fakes the Docker boundary so preparation tests run without Docker."""

from collections.abc import Sequence

from eval_prepare.prepare_error import PrepareError


class FakeContainerRuntime:
    def __init__(self, output: str = "", build_failure: str | None = None) -> None:
        self.output = output
        self.build_failure = build_failure
        self.built_contexts: list = []
        self.run_inputs: list[str] = []
        self.run_commands: list[Sequence[str]] = []
        self.removed_images: list[str] = []

    def build_image(self, context) -> str:
        self.built_contexts.append(context)
        if self.build_failure:
            raise PrepareError(self.build_failure)
        return "fake-image"

    def run_with_input(
        self,
        image: str,
        command: Sequence[str],
        working_directory: str,
        standard_input: str,
    ) -> str:
        self.run_commands.append(command)
        self.run_inputs.append(standard_input)
        return self.output

    def remove_image(self, image: str) -> None:
        self.removed_images.append(image)
