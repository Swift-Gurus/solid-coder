"""Verifies exact recursive preservation of workflow artifacts."""

import unittest
from pathlib import Path

"""
solid-name: ArtifactTreeAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies every preserved workflow artifact matches the source tree exactly.
"""


class ArtifactTreeAssertions:
    def __init__(self, assertions: unittest.TestCase) -> None:
        self._assertions = assertions

    def verify(self, source: Path, preserved: Path) -> None:
        source_files = sorted(
            path.relative_to(source) for path in source.rglob("*") if path.is_file()
        )
        preserved_files = sorted(
            path.relative_to(preserved)
            for path in preserved.rglob("*")
            if path.is_file()
        )
        self._assertions.assertEqual(preserved_files, source_files)
        for relative_path in source_files:
            self._assertions.assertEqual(
                (preserved / relative_path).read_bytes(),
                (source / relative_path).read_bytes(),
            )
