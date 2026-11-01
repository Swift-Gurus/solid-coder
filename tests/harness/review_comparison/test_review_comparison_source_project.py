"""Verifies the controlled source project used by review comparisons."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_HARNESS = Path(__file__).resolve().parents[3] / "testSupport/harness"
if str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))

from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)
from testSupport.shared.git_fixture.git_command_runner import GitCommandRunner

"""
solid-name: TestReviewComparisonSourceProject
solid-category: unit-test
solid-description: Verifies isolated source projects for controlled review comparisons.
"""


class TestReviewComparisonSourceProject(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = ReviewComparisonSourceProject.create

    def test_source_project_has_its_own_git_root(self) -> None:
        project = self.sut()
        self.addCleanup(project.cleanup)

        git_root = (
            GitCommandRunner(project.root).run("rev-parse", "--show-toplevel").stdout
        )

        self.assertEqual(Path(git_root.strip()).resolve(), project.root.resolve())

    def test_materializes_only_the_locked_source_files(self) -> None:
        project = self.sut()
        self.addCleanup(project.cleanup)

        source_paths = sorted(
            path.relative_to(project.root).as_posix()
            for path in project.root.rglob("*.swift")
        )

        self.assertEqual(
            source_paths,
            [
                "Sources/Candidates/ExistingCatalog.swift",
                "Sources/Candidates/ExistingCatalogServing.swift",
                "Sources/ReviewTarget.swift",
            ],
        )
        self.assertEqual(
            project.review_target,
            project.root / "Sources" / "ReviewTarget.swift",
        )

    def test_replaces_review_target_with_declared_principle_fixture(self) -> None:
        fixture = (
            Path(__file__).resolve().parents[3]
            / "testSupport/flow-engine/rules/srp/fixtures/fixture-1.swift"
        )

        project = self.sut(
            review_target_source=fixture,
        )
        self.addCleanup(project.cleanup)

        self.assertEqual(
            project.review_target.read_text(encoding="utf-8"),
            fixture.read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
