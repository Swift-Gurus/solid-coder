"""Checks that fixture Git commands cannot mutate their caller's repository."""

import os
import shlex
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from testSupport.shared.git_fixture.git_command_runner import GitCommandRunner
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_REPOSITORY_ROOT / "testSupport/harness/git"))

from git_isolation_test_case import GitIsolationTestCase

"""
solid-name: TestGitCommandRunner
solid-category: unit-test
solid-description: Verifies fixture Git command isolation, transient identity, and linked-worktree hook safety.
"""


class TestGitCommandRunner(GitIsolationTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.sut = GitCommandRunner(self.fixture_root)

    def test_commits_use_test_identity_without_persisting_it(self) -> None:
        GitWorkingTreeFixture(self.fixture_root).initialize()
        self.sut.run("commit", "--allow-empty", "-m", "fixture commit")

        self.assertEqual(
            self.sut.run("log", "-1", "--format=%an <%ae>|%cn <%ce>").stdout.strip(),
            "Test <test@example.com>|Test <test@example.com>",
        )
        config = self.sut.run("config", "--local", "--list").stdout
        self.assertNotIn("user.name=", config)
        self.assertNotIn("user.email=", config)

    def test_inherited_git_overrides_cannot_escape_the_fixture(self) -> None:
        foreign_config = self.root / "foreign.config"
        foreign_config.write_text("[user]\n\tname = Foreign\n", encoding="utf-8")
        hostile_environment = {
            **self.environment,
            "GIT_DIR": str(self.repository / ".git"),
            "GIT_COMMON_DIR": str(self.repository / ".git"),
            "GIT_WORK_TREE": str(self.repository),
            "GIT_INDEX_FILE": str(self.repository / ".git/index"),
            "GIT_OBJECT_DIRECTORY": str(self.repository / ".git/objects"),
            "GIT_CONFIG": str(foreign_config),
            "GIT_CONFIG_GLOBAL": str(foreign_config),
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.bare",
            "GIT_CONFIG_VALUE_0": "true",
            "GIT_AUTHOR_NAME": "Foreign",
            "GIT_AUTHOR_EMAIL": "foreign@example.invalid",
            "GIT_COMMITTER_NAME": "Foreign",
            "GIT_COMMITTER_EMAIL": "foreign@example.invalid",
        }

        with patch.dict(os.environ, hostile_environment, clear=True):
            self.sut.run("init")
            (self.fixture_root / "fixture.txt").write_text(
                "fixture\n", encoding="utf-8"
            )
            self.sut.run("add", "fixture.txt")
            self.sut.run("commit", "-m", "fixture commit")
            self.assertEqual(
                self.sut.run("log", "-1", "--format=%an|%cn").stdout.strip(),
                "Test|Test",
            )

        self.assertEqual(
            foreign_config.read_text(encoding="utf-8"), "[user]\n\tname = Foreign\n"
        )
        self.assertRepositoryUnchanged()
        self.assertEqual(self.sut.run("ls-files").stdout.strip(), "fixture.txt")

    def test_linked_worktree_push_hook_preserves_parent_git_metadata(self) -> None:
        parent = GitCommandRunner(self.repository)
        worktree = self.root / "worktree"
        parent.run("worktree", "add", "--detach", str(worktree))
        remote = self.root / "remote.git"
        parent.run("init", "--bare", str(remote))
        hooks = self.root / "hooks"
        hooks.mkdir()
        probe = _REPOSITORY_ROOT / "testSupport/harness/git/linked_worktree_hook.py"
        hook = hooks / "pre-push"
        hook.write_text(
            "#!/bin/sh\nexec "
            + shlex.join([sys.executable, str(probe), str(self.fixture_root)])
            + "\n",
            encoding="utf-8",
        )
        hook.chmod(0o755)

        result = subprocess.run(
            [
                "git",
                "-c",
                f"core.hooksPath={hooks}",
                "push",
                "--dry-run",
                str(remote),
                "HEAD:refs/heads/probe",
            ],
            check=False,
            cwd=worktree,
            env=self.environment,
            capture_output=True,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        output = result.stdout + result.stderr
        self.assertIn(f"Inherited GIT_DIR={self.repository}/.git/worktrees/", output)
        self.assertIn("Fixture commit completed", output)
        self.assertRepositoryUnchanged()
        self.assertEqual(self.sut.run("ls-files").stdout.strip(), "fixture.txt")
        self.assertEqual(
            self.sut.run("log", "-1", "--format=%an").stdout.strip(), "Test"
        )
