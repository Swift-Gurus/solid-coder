"""Checks source binding and declaration evidence without compiler lookup."""

from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.source_search_operation import SourceSearchOperation
from source.source_search_output import SourceSearchOutput

"""
solid-name: test_original_contract_and_destination_have_repository_identity
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies original contract and destination have repository identity through the existing composed parser boundary.
"""


def test_original_contract_and_destination_have_repository_identity(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    for role, name in (
        (actual.contract, "CatalogStoring"),
        (actual.destination, "MemoryCatalogStore"),
    ):
        evidence = role.resolution.model_dump(mode="json")
        assert evidence["kind"] == "repository_declaration"
        assert "symbol_id" not in evidence
        path = role.declaration_path
        assert path == project.path.parent / "Support/shared/MemoryCatalogStore.swift"
        assert evidence["content_sha256"] == sha256(path.read_bytes()).hexdigest()
        assert evidence["identity"]["unit_identity"]
        assert name in path.read_text().splitlines()[evidence["span"]["start"] - 1]
        assert role.reason
    assert (
        SourceTypeInspectionProvenance.model_validate_json(actual.model_dump_json())
        == actual
    )
    assert not project.path.exists()


"""
solid-name: test_parameter_shadowing_uses_nearest_contract
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies parameter shadowing uses nearest contract through the existing composed parser boundary.
"""


def test_parameter_shadowing_uses_nearest_contract(repository_project):
    fixture = (
        Path(__file__).resolve().parents[6]
        / "testSupport/mcp-server/source/analysis/provenance/fixtures/fixture-3.swift"
    )
    project = type(repository_project)(repository_project.root / "nested", fixture)
    inspection = next(item for item in project.inspections if item.operand == "store")
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert not project.path.exists()
    assert actual.contract.declaration_path == project.path
    assert actual.contract.resolution.kind == "repository_declaration"
    assert actual.contract.resolution.span.start == 1
    assert actual.contract.ownership == "developer"
    assert actual.verified, actual.limitations


"""
solid-name: test_destination_name_match_does_not_invent_operand_contract
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies destination name match does not invent operand contract through the existing composed parser boundary.
"""


def test_destination_name_match_does_not_invent_operand_contract(repository_project):
    fixture = (
        Path(__file__).resolve().parents[6]
        / "testSupport/mcp-server/source/analysis/provenance/fixtures/fixture-3.swift"
    )
    project = type(repository_project)(repository_project.root / "nested", fixture)
    inspection = next(item for item in project.inspections if item.operand == "value")
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert not actual.verified
    assert actual.contract.ownership == "unknown"
    assert actual.limitations
    assert actual.destination.resolution.kind == "repository_declaration"


"""
solid-name: test_missing_declarations_do_not_imply_external_ownership
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies missing declarations do not imply external ownership through the existing composed parser boundary.
"""


def test_missing_declarations_do_not_imply_external_ownership(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    for path in (project.path.parent / "Support").rglob("*.swift"):
        path.unlink()
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert not actual.verified
    assert actual.contract.ownership == "unknown"
    assert actual.destination.ownership == "unknown"
    assert actual.limitations


"""
solid-name: test_ambiguous_repository_matches_remain_unverified
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies duplicate declaration candidates remain ambiguous rather than selecting a convenient repository file.
"""


def test_ambiguous_repository_matches_remain_unverified(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    original = project.path.parent / "Support/shared/MemoryCatalogStore.swift"
    duplicate = project.path.parent / "Support/fixture/OtherStorage.swift"
    duplicate.write_bytes(original.read_bytes())
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert not actual.verified
    assert actual.destination.ownership == "unknown"
    assert actual.destination.resolution.kind == "ambiguous"
    assert actual.limitations


"""
solid-name: test_metadata_search_miss_is_not_external_ownership
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies a bounded metadata-search miss retains unknown ownership rather than establishing an external declaration.
"""


def test_metadata_search_miss_is_not_external_ownership(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    missed = SourceSearchOutput(
        candidates=[], files_scanned=6, files_with_frontmatter=6
    )
    with (
        patch.object(SourceSearchOperation, "execute", return_value=missed) as search,
        project.sessions().open(project.snapshot, project.root) as parser,
    ):
        actual = parser.parse(inspection)
    assert not actual.verified
    assert actual.contract.ownership == "unknown"
    assert actual.destination.ownership == "unknown"
    assert actual.limitations
    search.assert_called()


"""
solid-name: test_qualified_contract_does_not_bind_to_same_named_repository_declaration
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies a qualified SDK contract is not associated with a same-named repository declaration when semantic evidence is absent.
"""


def test_qualified_contract_does_not_bind_to_same_named_repository_declaration(
    repository_project,
):
    fixture = (
        Path(__file__).resolve().parents[6]
        / "testSupport/mcp-server/source/analysis/provenance/fixtures/fixture-4.swift"
    )
    project = type(repository_project)(repository_project.root / "nested", fixture)
    (inspection,) = project.inspections
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert actual.contract.ownership == "unknown"
    assert not actual.verified
    assert actual.destination.ownership == "developer"
    assert not project.path.exists()
