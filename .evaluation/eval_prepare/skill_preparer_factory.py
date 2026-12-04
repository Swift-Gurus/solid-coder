"""Builds a SkillPreparer wired with its collaborators."""

from pathlib import Path

from eval_prepare.command_running import CommandRunning
from eval_prepare.container_running import ContainerRunning
from eval_prepare.filesystem_directory_clearer import FilesystemDirectoryClearer
from eval_prepare.filesystem_file_copier import FilesystemFileCopier
from eval_prepare.flow_engine_smoke_test import FlowEngineSmokeTest
from eval_prepare.git_visible_files import GitVisibleFiles
from eval_prepare.json_line_reply_index import JsonLineReplyIndex
from eval_prepare.runtime_copier import RuntimeCopier
from eval_prepare.runtime_manifest_reader import RuntimeManifestReader
from eval_prepare.runtime_path_validator import RuntimePathValidator
from eval_prepare.skill_preparer import SkillPreparer
from eval_prepare.smoke_test_reply_checker import SmokeTestReplyChecker
from eval_prepare.smoke_test_requests import SmokeTestRequests
from eval_prepare.standard_json_decoder import StandardJsonDecoder

"""
solid-name: SkillPreparerFactory
solid-category: service
solid-description: Assembles a skill preparer for a repository and evaluation copy from the command and container boundaries.
"""


class SkillPreparerFactory:
    def __init__(self, runner: CommandRunning, container: ContainerRunning) -> None:
        self._runner = runner
        self._container = container

    def make(self, repository: Path, copy: Path) -> SkillPreparer:
        validator = RuntimePathValidator(repository, GitVisibleFiles(self._runner))
        checker = SmokeTestReplyChecker(
            JsonLineReplyIndex(StandardJsonDecoder()),
            SmokeTestRequests.INITIALIZE_ID,
            SmokeTestRequests.FLOW_START_ID,
        )
        return SkillPreparer(
            repository=repository,
            copy=copy,
            manifest_reader=RuntimeManifestReader(),
            copier=RuntimeCopier(
                validator, FilesystemDirectoryClearer(), FilesystemFileCopier()
            ),
            smoke_test=FlowEngineSmokeTest(
                self._container, SmokeTestRequests(), checker
            ),
        )
