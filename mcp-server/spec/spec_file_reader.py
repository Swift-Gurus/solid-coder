"""
solid-name: SpecFileReader
solid-category: service
solid-description: Reads recognized specification files and checks that their identifiers agree with their filenames.
"""

from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from spec.parse_frontmatter import extract_frontmatter, parse_yaml_simple
from spec.spec_naming import LEGACY_SPEC_FILENAME, SpecNaming

SPEC_ID_FIELDS = frozenset({"number", "parent"})


def parse_spec_query_frontmatter(path: Path) -> dict:
    content = path.read_text(encoding="utf-8")
    return parse_yaml_simple(
        extract_frontmatter(content) or "",
        coerce_scalars=False,
        text_fields=SPEC_ID_FIELDS,
    )


class SpecFileReading(Protocol):
    def accepts(self, path: Path) -> bool: ...
    def read(self, path: Path) -> dict: ...


class SpecFileReader(SpecFileReading):
    def __init__(
        self, naming: SpecNaming, parse_frontmatter: Callable[[Path], dict]
    ) -> None:
        self._naming = naming
        self._parse_frontmatter = parse_frontmatter

    def accepts(self, path: Path) -> bool:
        return (
            path.name == LEGACY_SPEC_FILENAME
            or self._naming.number_from_filename(path.name) is not None
        )

    def read(self, path: Path) -> dict:
        filename_number = self._naming.number_from_filename(path.name)
        if filename_number is None and path.name != LEGACY_SPEC_FILENAME:
            raise ValueError(f"{path} does not match any recognized spec filename.")
        fields = self._parse_frontmatter(path)
        if filename_number is not None and filename_number != fields.get("number"):
            raise ValueError(
                f"Spec number mismatch in {path}: filename has {filename_number!r}, "
                f"frontmatter has {fields.get('number')!r}."
            )
        return fields
