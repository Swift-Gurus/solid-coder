"""Clears previous active-run pointers before a live protocol case."""

from pathlib import Path

"""
solid-name: RunPointerCleaner
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Clears existing active-run pointers for isolated live protocol checks.
"""


class RunPointerCleaner:
    def clear(self, runs_directory: Path) -> None:
        if runs_directory.exists():
            for pointer in runs_directory.glob("active*.json"):
                pointer.unlink(missing_ok=True)
