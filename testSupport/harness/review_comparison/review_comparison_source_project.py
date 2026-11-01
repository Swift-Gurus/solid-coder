"""Provisions the controlled source project used by review comparisons."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from tempfile import TemporaryDirectory

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)

_TEMPLATE = (
    Path(__file__).resolve().parents[3]
    / "testSupport/shared/review-comparison/source_project"
)


"""
solid-name: ReviewComparisonSourceProject
solid-category: test-support
solid-spec: [SPEC-036, SPEC-041]
solid-description: Owns one isolated copy of the locked source-only project shared by legacy and workflow review comparisons.
"""


class ReviewComparisonSourceProject:
    def __init__(
        self,
        temporary_directory: TemporaryDirectory[str],
        root: Path,
    ) -> None:
        self._temporary_directory = temporary_directory
        self.root = root
        self.review_target = root / "Sources" / "ReviewTarget.swift"

    @classmethod
    def create(
        cls,
        review_target_source: Path | None = None,
        workflow_resources: Path | None = None,
    ) -> ReviewComparisonSourceProject:
        temporary_directory = tempfile.TemporaryDirectory(
            prefix="solid-coder-review-comparison-"
        )
        root = Path(temporary_directory.name)
        shutil.copytree(_TEMPLATE, root, dirs_exist_ok=True)
        GitWorkingTreeFixture(root).initialize()
        if workflow_resources is not None:
            shutil.copytree(
                workflow_resources, root / ".solid-coder/workflows/review-benchmarks"
            )
        if review_target_source is not None:
            shutil.copy2(
                review_target_source,
                root / "Sources" / "ReviewTarget.swift",
            )
        return cls(temporary_directory, root)

    def cleanup(self) -> None:
        self._temporary_directory.cleanup()
