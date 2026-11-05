"""Writes isolated hook-context documents for submission tests."""

import json
from pathlib import Path

"""
solid-name: SubmissionContextWriter
solid-category: unit-test
solid-description: Writes isolated review context documents for submission validation tests.
"""


class SubmissionContextWriter:
    def write(self, directory: Path, declared_directory: Path | None = None) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "hook-input.json").write_text(
            json.dumps(
                {
                    "file_path": "/src/Expected.swift",
                    "language": "Swift",
                    "output_dir": str(declared_directory or directory),
                    "expected_units": ["Foo"],
                }
            ),
            encoding="utf-8",
        )
