from source.repository_source_snapshot import RepositorySourceSnapshot
from source.repository_source_unit import RepositorySourceUnit
from source.repository_source_units_resolving import RepositorySourceUnitsResolving
from source.source_frontmatter import SourceFrontmatter
from source.whole_file_repository_source_unit_building import (
    WholeFileRepositorySourceUnitBuilding,
)

"""
solid-name: WholeFileSwiftDeclarationSearchUnitsResolver
solid-category: service
solid-spec: [SPEC-057]
solid-description: Gives declaration search one candidate and one syntax parse per Swift file regardless of its frontmatter or prepared review units.
"""


class WholeFileSwiftDeclarationSearchUnitsResolver(RepositorySourceUnitsResolving):
    def __init__(self, units: WholeFileRepositorySourceUnitBuilding) -> None:
        self._units = units

    def resolve(self, snapshot: RepositorySourceSnapshot) -> list[RepositorySourceUnit]:
        return [self._units.build(snapshot, SourceFrontmatter(), 0)]
