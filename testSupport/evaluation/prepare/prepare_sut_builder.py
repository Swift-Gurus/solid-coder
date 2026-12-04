"""Builds the preparation object graph and disposable repository/copy fixtures."""

import json
import subprocess
import sys
from pathlib import Path

from eval_prepare.command_result import CommandResult
from eval_prepare.skill_preparer import SkillPreparer
from eval_prepare.skill_preparer_factory import SkillPreparerFactory
from eval_prepare.subprocess_command_runner import SubprocessCommandRunner
from fake_container_runtime import FakeContainerRuntime

ENTRY_POINT = Path(__file__).resolve().parents[3] / ".evaluation" / "prepare.py"

GOOD_REPLIES = "\n".join(
    json.dumps(message)
    for message in (
        {"jsonrpc": "2.0", "id": 1, "result": {"capabilities": {}}},
        {"jsonrpc": "2.0", "id": 2, "result": {"isError": False, "content": []}},
    )
)


class PrepareSutBuilder:
    def __init__(self, root: Path) -> None:
        self.repository = root / "repository"
        self.copy = root / "copy"
        self.container = FakeContainerRuntime(output=GOOD_REPLIES)
        self._runner = SubprocessCommandRunner()
        self._git(["init", "-q", str(self.repository)], cwd=root)
        (self.repository / ".gitignore").write_text("ignored.txt\n")

    @property
    def environment(self) -> Path:
        return self.copy / "evals" / "environment"

    @property
    def runtime(self) -> Path:
        return self.environment / "runtime"

    def with_repository_file(
        self, relative: str, content: str = "x"
    ) -> "PrepareSutBuilder":
        target = self.repository / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        return self

    def with_tracked_file(self, relative: str) -> "PrepareSutBuilder":
        self.with_repository_file(relative)
        self._git(["add", relative], cwd=self.repository)
        return self

    def with_manifest(self, *lines: str) -> "PrepareSutBuilder":
        self.environment.mkdir(parents=True, exist_ok=True)
        (self.environment / "runtime.txt").write_text("\n".join(lines) + "\n")
        return self

    def with_container_output(self, output: str) -> "PrepareSutBuilder":
        self.container.output = output
        return self

    def with_build_failure(self, reason: str) -> "PrepareSutBuilder":
        self.container.build_failure = reason
        return self

    def make(self) -> SkillPreparer:
        self.environment.mkdir(parents=True, exist_ok=True)
        factory = SkillPreparerFactory(self._runner, self.container)
        return factory.make(self.repository, self.copy)

    def run_cli(self, *arguments: str) -> CommandResult:
        return self._runner.run(
            [sys.executable, str(ENTRY_POINT), *arguments],
            working_directory=self.repository,
        )

    def _git(self, arguments: list[str], cwd: Path) -> None:
        subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True)
