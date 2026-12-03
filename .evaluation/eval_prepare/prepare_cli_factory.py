"""Composition root that wires the real prepare command."""

import sys

from eval_prepare.docker_container_runtime import DockerContainerRuntime
from eval_prepare.prepare_cli import PrepareCli
from eval_prepare.skill_preparer_factory import SkillPreparerFactory
from eval_prepare.subprocess_command_runner import SubprocessCommandRunner
from eval_prepare.unique_image_tagger import UniqueImageTagger
from eval_prepare.uuid_token_generator import UuidTokenGenerator

"""
solid-name: PrepareCliFactory
solid-category: service
solid-description: Provides the production command that prepares a skill evaluation copy.
"""


class PrepareCliFactory:
    def make(self) -> PrepareCli:
        runner = SubprocessCommandRunner()
        tagger = UniqueImageTagger("solid-coder-eval-prepare", UuidTokenGenerator())
        container = DockerContainerRuntime(runner, tagger)
        return PrepareCli(
            runner, SkillPreparerFactory(runner, container), sys.stdout, sys.stderr
        )
