"""Protects semantic evidence and errors at the composed fallback boundary."""

from unittest.mock import patch

import pytest
from source.analysis.provenance.source_locationless_ownership_resolver import (
    SourceLocationlessOwnershipResolver,
)
from source.analysis.provenance.source_sdk_symbol import SourceSDKSymbol
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.provenance.source_unresolved_symbol import SourceUnresolvedSymbol
from source.source_search_operation import SourceSearchOperation

"""
solid-name: test_complete_primary_skips_repository_search
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies complete primary skips repository search through the existing composed parser boundary.
"""


def test_complete_primary_skips_repository_search(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    sdk = SourceLocationlessOwnershipResolver().resolve(
        SourceSDKSymbol(symbol_id="sdk:test", evidence="Semantic provider SDK proof"),
        project.root,
    )
    primary = SourceTypeInspectionProvenance(
        inspection=inspection,
        value=sdk,
        contract=sdk,
        destination=sdk,
        verified=True,
    )
    with (
        patch(
            "source.analysis.provenance.swift_inspection_provenance_parser.SwiftInspectionProvenanceParser.parse",
            return_value=primary,
        ),
        patch.object(
            SourceSearchOperation,
            "execute",
            side_effect=AssertionError("Unexpected repository search"),
        ) as search,
        project.sessions().open(project.snapshot, project.root) as parser,
    ):
        actual = parser.parse(inspection)
    assert actual == primary
    search.assert_not_called()


"""
solid-name: test_partial_sdk_evidence_survives_missing_destination_recovery
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies partial sdk evidence survives missing destination recovery through the existing composed parser boundary.
"""


def test_partial_sdk_evidence_survives_missing_destination_recovery(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    resolver = SourceLocationlessOwnershipResolver()
    sdk = resolver.resolve(
        SourceSDKSymbol(symbol_id="sdk:test", evidence="Semantic provider SDK proof"),
        project.root,
    )
    unknown = resolver.resolve(
        SourceUnresolvedSymbol(reason="Destination lookup unavailable"), project.root
    )
    primary = SourceTypeInspectionProvenance(
        inspection=inspection,
        value=sdk,
        contract=sdk,
        destination=unknown,
        verified=False,
        limitations=[unknown.reason],
    )
    with (
        patch(
            "source.analysis.provenance.swift_inspection_provenance_parser.SwiftInspectionProvenanceParser.parse",
            return_value=primary,
        ),
        project.sessions().open(project.snapshot, project.root) as parser,
    ):
        actual = parser.parse(inspection)
    assert actual.value == sdk
    assert actual.contract == sdk
    assert actual.destination.resolution.kind == "repository_declaration"
    assert actual.verified, actual.limitations
    assert not actual.limitations


"""
solid-name: test_ambiguous_semantic_binding_is_preserved
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies ambiguous semantic binding is preserved through the existing composed parser boundary.
"""


def test_ambiguous_semantic_binding_is_preserved(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    ambiguous = SourceLocationlessOwnershipResolver().resolve(
        SourceUnresolvedSymbol(kind="ambiguous", reason="Two semantic bindings"),
        project.root,
    )
    primary = SourceTypeInspectionProvenance(
        inspection=inspection,
        value=ambiguous,
        contract=ambiguous,
        destination=ambiguous,
        verified=False,
        limitations=[ambiguous.reason],
    )
    with (
        patch(
            "source.analysis.provenance.swift_inspection_provenance_parser.SwiftInspectionProvenanceParser.parse",
            return_value=primary,
        ),
        project.sessions().open(project.snapshot, project.root) as parser,
    ):
        actual = parser.parse(inspection)
    assert actual == primary


"""
solid-name: test_programming_error_propagates
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies programming error propagates through the existing composed parser boundary.
"""


def test_programming_error_propagates(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    with (
        patch(
            "source.analysis.provenance.swift_inspection_provenance_parser.SwiftInspectionProvenanceParser.parse",
            side_effect=ValueError("invalid inspection"),
        ),
        project.sessions().open(project.snapshot, project.root) as parser,
        pytest.raises(ValueError, match="invalid inspection"),
    ):
        parser.parse(inspection)
