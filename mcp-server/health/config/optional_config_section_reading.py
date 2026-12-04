"""
solid-name: OptionalConfigSectionReading
solid-category: abstraction
solid-description: Contract for reading a layered config section while preserving absence.
"""

from pathlib import Path
from typing import Protocol


class OptionalConfigSectionReading(Protocol):
    def __call__(
        self,
        section: str,
        *,
        _cwd: Path | None = None,
        _fallback_cwd: Path | None = None,
    ) -> dict | None: ...
