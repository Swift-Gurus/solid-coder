"""Checks safe initialization and reuse of disposable Git repositories."""

import sys
from pathlib import Path

from testSupport.shared.git_fixture.git_command_runner import GitCommandRunner
from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "testSupport/harness/git"))

from git_isolation_test_case import GitIsolationTestCase

"""
solid-name: TestGitWorkingTreeFixture
solid-category: unit-test
solid-description: Verifies safe disposable repository initialization and rejection of unrelated existing repositories.
"""


class TestGitWorkingTreeFixture(GitIsolationTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.sut = GitWorkingTreeFixture

    def test_unowned_normal_linked_and_bare_repositories_are_rejected(self) -> None:
        commands = GitCommandRunner(self.repository)
        worktree = self.root / "worktree"
        commands.run("worktree", "add", "--detach", str(worktree))
        bare = self.root / "bare.git"
        commands.run("init", "--bare", str(bare))
        bare_config = (bare / "config").read_bytes()
        worktree_marker = (worktree / ".git").read_bytes()

        for root in (self.repository, worktree, bare):
            with (
                self.subTest(root=root),
                self.assertRaisesRegex(
                    AssertionError, "Refusing to initialize an existing"
                ),
            ):
                self.sut(root).initialize()

        self.assertRepositoryUnchanged()
        self.assertEqual((bare / "config").read_bytes(), bare_config)
        self.assertEqual((worktree / ".git").read_bytes(), worktree_marker)

    def test_nested_fixture_can_be_reused_without_reinitializing_git(self) -> None:
        nested = self.repository / "nested"
        nested.mkdir()
        self.sut(nested).initialize()
        commands = GitCommandRunner(nested)
        commands.run("commit", "--allow-empty", "-m", "fixture commit")
        head = commands.run("rev-parse", "HEAD").stdout
        metadata = {
            path: path.read_bytes()
            for path in (nested / ".git").rglob("*")
            if path.is_file()
        }

        self.sut(nested).initialize()

        self.assertEqual(
            commands.run("rev-parse", "--show-toplevel").stdout.strip(), str(nested)
        )
        self.assertEqual(commands.run("rev-parse", "HEAD").stdout, head)
        for path, content in metadata.items():
            self.assertEqual(path.read_bytes(), content, str(path))
        self.assertRepositoryUnchanged()
