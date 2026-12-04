"""Composes typed repository source search."""

from harness.path.path_builder import PathBuilder
from harness.project_context import ProjectDirectoryReading
from harness.storage.sha256_content_hasher import Sha256ContentHasher
from health.config.hc_config_core import find_repository_root
from search.file_searcher import FileSearcher
from source.default_repository_source_exclusions import (
    DEFAULT_REPOSITORY_SOURCE_EXCLUDED_DIRECTORIES,
)
from source.exact_source_search_evidence_resolver import (
    ExactSourceSearchEvidenceResolver,
)
from source.exact_source_search_match_kind_resolver import (
    ExactSourceSearchMatchKindResolver,
)
from source.exact_source_search_matches_resolver import (
    ExactSourceSearchMatchesResolver,
)
from source.exact_source_tokens_resolver_factory import (
    ExactSourceTokensResolverFactory,
)
from source.filtered_repository_source_files_discoverer import (
    FilteredRepositorySourceFilesDiscoverer,
)
from source.frontmatter_repository_source_units_resolver import (
    FrontmatterRepositorySourceUnitsResolver,
)
from source.os_directory_tree_walker import OsDirectoryTreeWalker
from source.repository_source_files_discovering import RepositorySourceFilesDiscovering
from source.repository_source_snapshots_collector import (
    RepositorySourceSnapshotsCollector,
)
from source.repository_source_unit_projector import RepositorySourceUnitProjector
from source.repository_source_units_resolving import RepositorySourceUnitsResolving
from source.repository_target_resolver import RepositoryTargetResolver
from source.source_frontmatter_reader_factory import SourceFrontmatterReaderFactory
from source.source_frontmatter_selector import SourceFrontmatterSelector
from source.source_search_matches_resolving import SourceSearchMatchesResolving
from source.source_search_operation import SourceSearchOperation
from source.source_unit_exclusion_checker import SourceUnitExclusionChecker
from source.utf8_source_slice_resolver import UTF8SourceSliceResolver
from source.whole_file_repository_source_unit_builder import (
    WholeFileRepositorySourceUnitBuilder,
)
from utils.path_file_system_reader import PathFileSystemReader

"""
solid-name: SourceSearchOperationFactory
solid-category: factory
solid-spec: [SPEC-040, SPEC-060]
solid-description: Provides repository source search operations.
"""


class SourceSearchOperationFactory:
    def make_files(self) -> RepositorySourceFilesDiscovering:
        return FilteredRepositorySourceFilesDiscoverer(
            tree=OsDirectoryTreeWalker(),
            excluded_directories=DEFAULT_REPOSITORY_SOURCE_EXCLUDED_DIRECTORIES,
        )

    def make_file_search(
        self, project_directory: ProjectDirectoryReading
    ) -> FileSearcher:
        return FileSearcher(
            files=self.make_files(),
            file_system=PathFileSystemReader(),
            project_directory=project_directory,
            targets=RepositoryTargetResolver(find_repository_root),
        )

    def make(
        self,
        project_directory: ProjectDirectoryReading,
        matches: SourceSearchMatchesResolving | None = None,
        units: RepositorySourceUnitsResolving | None = None,
    ) -> SourceSearchOperation:
        targets = RepositoryTargetResolver(find_repository_root)
        frontmatter_reader = SourceFrontmatterReaderFactory().make()
        source_units = units or FrontmatterRepositorySourceUnitsResolver(
            frontmatter_reader=frontmatter_reader,
            unit_builder=WholeFileRepositorySourceUnitBuilder(),
            projector=RepositorySourceUnitProjector(
                frontmatter=SourceFrontmatterSelector(),
                source_slice=UTF8SourceSliceResolver(),
            ),
        )
        return SourceSearchOperation(
            snapshots=RepositorySourceSnapshotsCollector(
                files=self.make_files(),
                content_hasher=Sha256ContentHasher(),
                targets=targets,
            ),
            units=source_units,
            matches=matches
            or ExactSourceSearchMatchesResolver(
                kind=ExactSourceSearchMatchKindResolver(),
                evidence=ExactSourceSearchEvidenceResolver(
                    tokens=ExactSourceTokensResolverFactory().make()
                ),
            ),
            exclusion=SourceUnitExclusionChecker(PathBuilder()),
            project_directory=project_directory,
            targets=targets,
        )
