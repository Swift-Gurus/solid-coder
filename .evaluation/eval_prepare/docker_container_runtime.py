"""Implements the container boundary with the Docker CLI."""

from collections.abc import Sequence
from pathlib import Path

from eval_prepare.command_result import CommandResult
from eval_prepare.command_running import CommandRunning
from eval_prepare.container_running import ContainerRunning
from eval_prepare.image_tagging import ImageTagging
from eval_prepare.prepare_error import PrepareError

BUILD_TIMEOUT_SECONDS = 1800
RUN_TIMEOUT_SECONDS = 300
REMOVE_TIMEOUT_SECONDS = 120

"""
solid-name: DockerContainerRuntime
solid-category: service
solid-description: Builds a container image, runs a command in it with input and removes it through Docker.
"""


class DockerContainerRuntime(ContainerRunning):
    def __init__(self, runner: CommandRunning, tagger: ImageTagging) -> None:
        self._runner = runner
        self._tagger = tagger

    def build_image(self, context: Path) -> str:
        tag = self._tagger.next_tag()
        result = self._runner.run(
            ["docker", "build", "--quiet", "--tag", tag, str(context)],
            timeout=BUILD_TIMEOUT_SECONDS,
        )
        self._require_success(result, "docker build")
        return tag

    def run_with_input(
        self,
        image: str,
        command: Sequence[str],
        working_directory: str,
        standard_input: str,
    ) -> str:
        result = self._runner.run(
            [
                "docker",
                "run",
                "--rm",
                "-i",
                "--workdir",
                working_directory,
                image,
                *command,
            ],
            standard_input=standard_input,
            timeout=RUN_TIMEOUT_SECONDS,
        )
        self._require_success(result, "docker run")
        return result.stdout

    def remove_image(self, image: str) -> None:
        result = self._runner.run(
            ["docker", "image", "rm", "--force", image], timeout=REMOVE_TIMEOUT_SECONDS
        )
        self._require_success(result, "docker image rm")

    def _require_success(self, result: CommandResult, action: str) -> None:
        if result.returncode != 0:
            raise PrepareError(f"{action} failed: {result.stderr.strip()}")
