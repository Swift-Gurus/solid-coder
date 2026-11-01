"""Composes per-document Swift semantic inspection capabilities."""

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path

import tree_sitter_swift
from gate.default_exclusion_checker_factory import ExclusionPolicyCreating
from harness.project_context import ProjectDirectory
from harness.storage.sha256_content_hasher import Sha256ContentHasher
from source.analysis.declarations.tree_sitter_swift_scope_parser import (
    TreeSitterSwiftScopeParser,
)
from source.analysis.operations.candidate_source_analysis_visitor import (
    CandidateSourceAnalysisVisitor,
)
from source.analysis.operations.source_candidate_analysis_operation import (
    SourceCandidateAnalysisOperation,
)
from source.analysis.provenance.file_uri_path_parser import FileUriPathParser
from source.analysis.provenance.repository_fallback_inspection_parser import (
    RepositoryFallbackInspectionParser,
)
from source.analysis.provenance.repository_inspection_provenance_parser import (
    RepositoryInspectionProvenanceParser,
)
from source.analysis.provenance.semantic_symbol_kind import SemanticSymbolKind
from source.analysis.provenance.session.initializing_swift_inspection_parser import (
    InitializingSwiftInspectionParser,
)
from source.analysis.provenance.session.sourcekit_inspection_session import (
    SourceKitInspectionSession,
)
from source.analysis.provenance.source_declaration_ownership_resolver import (
    SourceDeclarationOwnershipResolver,
)
from source.analysis.provenance.source_locationless_ownership_resolver import (
    SourceLocationlessOwnershipResolver,
)
from source.analysis.provenance.source_symbol_ownership_resolver import (
    SourceSymbolOwnershipResolver,
)
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.provenance.sourcekit_document import SemanticSymbolLookingUp
from source.analysis.provenance.sourcekit_document_factory import (
    SemanticDocumentOpening,
)
from source.analysis.provenance.sourcekit_symbol_resolution_parser import (
    SourceKitSymbolResolutionParser,
)
from source.analysis.provenance.swift_binding_annotation_parser import (
    SwiftBindingAnnotationParser,
)
from source.analysis.provenance.swift_inspection_binding_parser import (
    SwiftInspectionBindingParser,
)
from source.analysis.provenance.swift_inspection_provenance_parser import (
    SwiftInspectionProvenanceParser,
)
from source.analysis.provenance.swift_type_reference_position_parser import (
    SwiftTypeReferencePositionParser,
)
from source.analysis.provenance.swift_value_contract_parser import (
    SwiftValueContractParser,
)
from source.analysis.provenance.swift_value_reference_position_parser import (
    SwiftValueReferencePositionParser,
)
from source.analysis.provenance.utf8_semantic_offset_resolver import (
    UTF8SemanticOffsetResolver,
)
from source.analysis.relationships.source_reference_candidate_resolver import (
    SourceReferenceCandidateResolver,
)
from source.analysis.tree_sitter_node_span_parser import TreeSitterNodeSpanParser
from source.analysis.tree_sitter_nodes_parser import TreeSitterNodesParser
from source.analysis.tree_sitter_swift_binding_names_parser import (
    TreeSitterSwiftBindingNamesParser,
)
from source.analysis.tree_sitter_swift_member_names_parser import (
    TreeSitterSwiftMemberNamesParser,
)
from source.analysis.tree_sitter_syntax_parser import (
    SourceSyntaxParsing,
    TreeSitterSyntaxParser,
)
from source.analysis.type_inspections.source_type_inspection import SourceTypeInspection
from source.read_source_candidates_operation_factory import (
    ReadSourceCandidatesOperationFactory,
)
from source.repository_source_snapshot import RepositorySourceSnapshot
from source.source_analysis_operation_factory import SourceAnalysisOperationFactory
from source.source_search_operation_factory import SourceSearchOperationFactory
from tree_sitter import Language, Parser

"""
solid-name: SwiftInspectionSessionFactory
solid-category: factory
solid-spec: [SPEC-064]
solid-description: Creates document-scoped Swift inspection resolvers.
"""


class SwiftInspectionSessionFactory(
    SemanticDocumentOpening[
        SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]
    ]
):
    def __init__(
        self,
        documents: SemanticDocumentOpening[SemanticSymbolLookingUp],
        exclusions: ExclusionPolicyCreating,
    ) -> None:
        self._documents = documents
        self._exclusions = exclusions

    @contextmanager
    def open(
        self, snapshot: RepositorySourceSnapshot, project_root: Path
    ) -> Iterator[
        SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]
    ]:
        tree = TreeSitterSyntaxParser(
            Parser(Language(tree_sitter_swift.language()))
        ).parse(snapshot.content)
        paths = FileUriPathParser()
        positions = SwiftTypeReferencePositionParser(
            TreeSitterNodesParser(frozenset(), frozenset())
        )
        types = SourceKitSymbolResolutionParser(
            allowed_kinds=frozenset(
                {
                    SemanticSymbolKind.CLASS,
                    SemanticSymbolKind.INTERFACE,
                    SemanticSymbolKind.STRUCT,
                    SemanticSymbolKind.ENUM,
                }
            ),
            paths=paths,
        )
        ownership = SourceSymbolOwnershipResolver(
            declarations=SourceDeclarationOwnershipResolver(
                self._exclusions.create(project_root)
            ),
            locationless=SourceLocationlessOwnershipResolver(),
        )
        with ExitStack() as scope:
            document = SourceKitInspectionSession(
                self._documents, snapshot, project_root, scope
            )
            original = SwiftInspectionProvenanceParser(
                tree=tree,
                document=document,
                positions=positions,
                value_positions=SwiftValueReferencePositionParser(),
                values=SourceKitSymbolResolutionParser(frozenset(), paths),
                contracts=SwiftValueContractParser(
                    source=snapshot,
                    annotations=SwiftBindingAnnotationParser(tree),
                    document=document,
                    paths=paths,
                    offsets=UTF8SemanticOffsetResolver(),
                    positions=positions,
                    types=types,
                ),
                types=types,
                ownership=ownership,
                project_root=project_root,
            )
            project = ProjectDirectory(path=project_root)
            analyzer = SourceAnalysisOperationFactory().make(project)
            spans = TreeSitterNodeSpanParser()
            repository = RepositoryInspectionProvenanceParser(
                snapshot=snapshot,
                project_root=project_root,
                bindings=SwiftInspectionBindingParser(
                    lookup=tree.root_node.descendant_for_byte_range,
                    names=TreeSitterSwiftMemberNamesParser(
                        TreeSitterSwiftBindingNamesParser()
                    ),
                    scopes=TreeSitterSwiftScopeParser(spans),
                ),
                annotations=SwiftBindingAnnotationParser(tree),
                positions=positions,
                spans=spans,
                search=SourceSearchOperationFactory().make(project),
                analyses=SourceCandidateAnalysisOperation(
                    reader=ReadSourceCandidatesOperationFactory(project).make(),
                    analyzer=analyzer,
                    candidate_visitor=CandidateSourceAnalysisVisitor(analyzer),
                ),
                references=SourceReferenceCandidateResolver(),
                ownership=ownership,
                hasher=Sha256ContentHasher(),
                max_candidates=20,
                max_bytes_per_candidate=65_536,
            )
            yield RepositoryFallbackInspectionParser(
                primary=InitializingSwiftInspectionParser(original, document),
                repository=repository,
                unresolved=SourceLocationlessOwnershipResolver(),
                project_root=project_root,
                recoverable_errors=(OSError,),
            )
