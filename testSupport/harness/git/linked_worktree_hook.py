"""Exercises fixture commands inside a real linked-worktree push hook."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from testSupport.shared.git_fixture.git_command_runner import GitCommandRunner
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)
from testSupport.shared.git_fixture.working_tree_files import WorkingTreeFiles

if __name__ == "__main__":
    print(f"Inherited GIT_DIR={os.environ.get('GIT_DIR')}", flush=True)
    root = Path(sys.argv[1])
    GitWorkingTreeFixture(root).initialize()
    WorkingTreeFiles(root).write("fixture.txt", "fixture content\n")
    commands = GitCommandRunner(root)
    commands.run("add", "fixture.txt")
    commands.run("commit", "-m", "fixture commit")
    print("Fixture commit completed", flush=True)
    raise SystemExit(1)  # Stop the push after exercising its hook.
