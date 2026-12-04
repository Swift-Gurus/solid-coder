"""Prepares the evaluation copy of a skill: copies runtime files and smoke-tests them."""

from pathlib import Path

from eval_prepare.runtime_copier import RuntimeCopier
from eval_prepare.runtime_manifest_reader import RuntimeManifestReader
from eval_prepare.smoke_testing import SmokeTesting

"""
solid-name: SkillPreparer
solid-category: service
solid-description: Prepares a skill evaluation copy by gathering its declared runtime files and verifying the environment.
"""


class SkillPreparer:
    def __init__(
        self,
        repository: Path,
        copy: Path,
        manifest_reader: RuntimeManifestReader,
        copier: RuntimeCopier,
        smoke_test: SmokeTesting,
    ) -> None:
        self._repository = repository
        self._environment = copy / "evals" / "environment"
        self._manifest_reader = manifest_reader
        self._copier = copier
        self._smoke_test = smoke_test

    def prepare(self) -> bool:
        manifest = self._environment / "runtime.txt"
        if not manifest.is_file():
            return False
        entries = self._manifest_reader.read(manifest)
        self._copier.copy(self._repository, entries, self._environment / "runtime")
        self._smoke_test.run(self._environment)
        return True
