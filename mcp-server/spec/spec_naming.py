"""
solid-name: SpecNaming
solid-category: model
solid-description: Recognizes specification filenames and formats new specification numbers and filenames.
"""

import re
from collections.abc import Iterable

from health.config.specs_config import SpecsConfig

LEGACY_SPEC_FILENAME = "Spec.md"


class SpecNaming:
    def __init__(self, settings: SpecsConfig | None) -> None:
        self._settings = settings
        prefix = settings.prefix if settings is not None else "SPEC"
        self._prefix = f"{prefix}-" if prefix else ""

    def number_from_filename(self, filename: str) -> str | None:
        if self._settings is None or not filename.endswith(self._settings.extension):
            return None
        number = filename.removesuffix(self._settings.extension)
        if number.startswith(self._prefix) and re.fullmatch(
            r"[0-9]+", number[len(self._prefix) :]
        ):
            return number
        return None

    def filename_for(self, number: str) -> str:
        if self._settings is None:
            return LEGACY_SPEC_FILENAME
        filename = f"{number}{self._settings.extension}"
        if self.number_from_filename(filename) is None:
            raise ValueError(
                f"Spec number {number!r} does not match the configured naming rule."
            )
        if len(number) - len(self._prefix) < self._settings.number_width:
            raise ValueError(
                f"Spec number {number!r} must have at least {self._settings.number_width} digits."
            )
        return filename

    def next_number(self, numbers: Iterable[str]) -> str:
        if self._settings is None:
            pattern = re.compile(r"^SPEC-(\d+)")
            width = 3
        else:
            pattern = re.compile(r"(?:^|-)([0-9]+)$")
            width = self._settings.number_width
        highest = max(
            (
                int(match.group(1))
                for number in numbers
                if (match := pattern.search(number))
            ),
            default=0,
        )
        return f"{self._prefix}{highest + 1:0{width}d}"
