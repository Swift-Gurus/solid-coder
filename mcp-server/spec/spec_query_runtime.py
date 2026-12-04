"""
solid-name: SpecQueryRuntime
solid-category: service
solid-description: Binds spec catalog queries and number generation to the selected tree.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from health.config.hc_config_core import read_optional_section

from spec.spec_catalog import SpecCatalog
from spec.spec_file_reader import SpecFileReader, parse_spec_query_frontmatter
from spec.spec_naming import SpecNaming
from spec.spec_root_selection import record_spec_root
from spec.spec_workspace import SpecWorkspace


@dataclass(frozen=True)
class SpecQueryRuntime:
    root: Path
    naming: SpecNaming
    catalog: SpecCatalog

    def next_number(self) -> dict[str, str]:
        records = self.catalog.load(self.root)
        return {"next": self.naming.next_number(record["number"] for record in records)}


@contextmanager
def open_spec_query(
    directory: Path, override: str | None
) -> Iterator[SpecQueryRuntime]:
    workspace = SpecWorkspace(directory, read_optional_section)
    selection = workspace.root(override)
    naming = workspace.naming_for(selection.path)
    reader = SpecFileReader(naming, parse_spec_query_frontmatter)
    yield SpecQueryRuntime(selection.path, naming, SpecCatalog(reader))
    if selection.requested:
        record_spec_root(directory, selection.path)
