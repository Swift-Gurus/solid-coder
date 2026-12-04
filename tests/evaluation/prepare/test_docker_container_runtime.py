"""Checks the Docker boundary issues the expected commands."""

from pathlib import Path

import pytest
from eval_prepare.command_result import CommandResult
from eval_prepare.docker_container_runtime import DockerContainerRuntime
from eval_prepare.prepare_error import PrepareError
from fake_command_runner import FakeCommandRunner
from fake_image_tagger import FakeImageTagger


class TestDockerContainerRuntime:
    def test_builds_tagged_image_from_context(self, tmp_path: Path) -> None:
        runner = FakeCommandRunner()

        image = DockerContainerRuntime(runner, FakeImageTagger("tag1")).build_image(
            tmp_path
        )

        assert image == "tag1"
        assert runner.calls == [
            ["docker", "build", "--quiet", "--tag", "tag1", str(tmp_path)]
        ]

    def test_build_failure_includes_docker_output(self, tmp_path: Path) -> None:
        runner = FakeCommandRunner([CommandResult(1, "", "no daemon")])

        with pytest.raises(PrepareError, match="no daemon"):
            DockerContainerRuntime(runner, FakeImageTagger("tag1")).build_image(
                tmp_path
            )

    def test_runs_interactive_with_input_and_removes_image(self) -> None:
        runner = FakeCommandRunner([CommandResult(0, "out", "")])
        runtime = DockerContainerRuntime(runner, FakeImageTagger("tag1"))

        output = runtime.run_with_input(
            "img", ["python3.12", "s.py"], "/workspace", "in"
        )
        runtime.remove_image("img")

        assert output == "out"
        assert runner.inputs[0] == "in"
        assert runner.calls == [
            [
                "docker",
                "run",
                "--rm",
                "-i",
                "--workdir",
                "/workspace",
                "img",
                "python3.12",
                "s.py",
            ],
            ["docker", "image", "rm", "--force", "img"],
        ]
