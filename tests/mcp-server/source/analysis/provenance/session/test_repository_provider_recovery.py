"""Reproduces source-only recovery through the current session factory."""

from shutil import which

import pytest
from source.analysis.provenance.sourcekit_document_factory import (
    SourceKitDocumentFactory,
)

"""
solid-name: test_empty_semantic_reply_recovers_original_cast
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies empty semantic reply recovers original cast through the existing composed parser boundary.
"""


def test_empty_semantic_reply_recovers_original_cast(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    assert inspection.expression == "store as? MemoryCatalogStore"
    assert not (project.root / "Package.swift").exists()
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    assert not project.path.exists()
    assert actual.verified, actual.model_dump(mode="json")
    assert actual.inspection == inspection
    assert actual.value.ownership == "developer"
    assert actual.contract.ownership == "developer"
    assert actual.destination.ownership == "developer"


"""
solid-name: test_real_sourcekit_source_only_reproduction
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies real sourcekit source only reproduction through the existing composed parser boundary.
"""


@pytest.mark.skipif(
    not (which("sourcekit-lsp") or which("xcrun")),
    reason="Requires Swift semantic tooling",
)
def test_real_sourcekit_source_only_reproduction(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    with project.sessions(SourceKitDocumentFactory().make()).open(
        project.snapshot, project.root
    ) as parser:
        actual = parser.parse(inspection)
    assert not project.path.exists()
    assert not (project.root / "Package.swift").exists()
    assert actual.verified, actual.model_dump(mode="json")
    assert actual.contract.ownership == "developer"
    assert actual.destination.ownership == "developer"


"""
solid-name: test_unavailable_startup_recovers_once_per_batch
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies unavailable startup recovers once per batch through the existing composed parser boundary.
"""


def test_unavailable_startup_recovers_once_per_batch(repository_project):
    project = repository_project
    (inspection,) = project.inspections
    project.context.__enter__.side_effect = TimeoutError("readiness deadline")
    results, failures = [], []
    with project.sessions().open(project.snapshot, project.root) as parser:
        for _ in range(2):
            try:
                results.append(parser.parse(inspection))
            except TimeoutError as error:
                failures.append(str(error))
    assert failures == [], "Recognized provider unavailability must reach fallback"
    assert project.context.__enter__.call_count == 1
    for actual in results:
        assert actual.verified, actual.limitations
        assert not actual.limitations
        assert any("readiness" in reason for reason in actual.attempt_diagnostics)
    project.document.lookup.assert_not_called()
