"""Lists tracked or untracked-but-not-ignored files under a repository path."""

from pathlib import Path

from eval_prepare.command_running import CommandRunning
from eval_prepare.file_listing import FileListing
from eval_prepare.prepare_error import PrepareError


class GitVisibleFiles(FileListing):
    def __init__(self, runner: CommandRunning) -> None:
        self._runner = runner

    def list(self, repository: Path, path: str) -> list[str]:
        result = self._runner.run(
            [
                "git",
                "ls-files",
                "--cached",
                "--others",
                "--exclude-standard",
                "-z",
                "--",
                path,
            ],
            working_directory=repository,
        )
        if result.returncode != 0:
            raise PrepareError(
                f"git ls-files failed for {path}: {result.stderr.strip()}"
            )
        return sorted({name for name in result.stdout.split("\0") if name})
