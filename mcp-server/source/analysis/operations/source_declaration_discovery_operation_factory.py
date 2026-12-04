import tree_sitter_swift
from harness.project_context import ProjectDirectoryReading
from source.analysis.declarations.swift_declaration_search_matches_resolver import (
    SwiftDeclarationSearchMatchesResolver,
)
from source.analysis.declarations.swift_type_declaration_names import (
    SwiftTypeDeclarationNames,
)
from source.analysis.declarations.whole_file_swift_declaration_search_units_resolver import (
    WholeFileSwiftDeclarationSearchUnitsResolver,
)
from source.analysis.operations.candidate_source_analysis_visitor import (
    CandidateSourceAnalysisVisitor,
)
from source.analysis.operations.source_candidate_analysis_operation import (
    SourceCandidateAnalysisOperation,
)
from source.analysis.operations.source_declaration_discovery_operation import (
    SourceDeclarationDiscoveryOperation,
)
from source.analysis.relationships.source_contract_owners_resolver import (
    SourceContractOwnersResolver,
)
from source.analysis.relationships.source_reference_candidate_resolver import (
    SourceReferenceCandidateResolver,
)
from source.analysis.relationships.source_related_declarations_selector import (
    SourceRelatedDeclarationsSelector,
)
from source.analysis.relationships.source_relationship_resolver import (
    SourceRelationshipResolver,
)
from source.analysis.tree_sitter_nodes_parser import TreeSitterNodesParser
from source.analysis.tree_sitter_syntax_parser import TreeSitterSyntaxParser
from source.read_source_candidates_operation_factory import (
    ReadSourceCandidatesOperationFactory,
)
from source.source_analysis_operation_factory import SourceAnalysisOperationFactory
from source.source_search_operation_factory import SourceSearchOperationFactory
from source.whole_file_repository_source_unit_builder import (
    WholeFileRepositorySourceUnitBuilder,
)
from tree_sitter import Language, Parser

"""
solid-name: SourceDeclarationDiscoveryOperationFactory
solid-category: factory
solid-spec: [SPEC-057]
solid-description: Creates repository-scoped declaration discovery capabilities for related source definitions and implementations.
"""


class SourceDeclarationDiscoveryOperationFactory:
    def __init__(self, project_directory: ProjectDirectoryReading) -> None:
        self._project_directory = project_directory

    def make(self) -> SourceDeclarationDiscoveryOperation:
        analyzer = SourceAnalysisOperationFactory().make(self._project_directory)
        search = SourceSearchOperationFactory()
        return SourceDeclarationDiscoveryOperation(
            searcher=search.make(self._project_directory),
            swift_declaration_searcher=search.make(
                self._project_directory,
                units=WholeFileSwiftDeclarationSearchUnitsResolver(
                    WholeFileRepositorySourceUnitBuilder()
                ),
                matches=SwiftDeclarationSearchMatchesResolver(
                    syntax=TreeSitterSyntaxParser(
                        Parser(Language(tree_sitter_swift.language()))
                    ),
                    declarations=SwiftTypeDeclarationNames(
                        TreeSitterNodesParser(
                            excluded_node_types=frozenset(
                                {"comment", "multiline_comment"}
                            ),
                            excluded_fields=frozenset({"text"}),
                        )
                    ),
                ),
            ),
            analyzer=SourceCandidateAnalysisOperation(
                reader=ReadSourceCandidatesOperationFactory(
                    self._project_directory
                ).make(),
                analyzer=analyzer,
                candidate_visitor=CandidateSourceAnalysisVisitor(analyzer),
            ),
            relationships=SourceRelationshipResolver(
                SourceReferenceCandidateResolver()
            ),
            related_declarations=SourceRelatedDeclarationsSelector(),
            contract_owners=SourceContractOwnersResolver(),
        )
