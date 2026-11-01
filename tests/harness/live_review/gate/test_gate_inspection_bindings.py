"""Exercises persisted gate verification with compiler and repository identities."""

from importlib import import_module

import pytest
from source.analysis.provenance.source_declaration_symbol import SourceDeclarationSymbol

repository_project = import_module(
    "testSupport.mcp-server.source.analysis.provenance.repository_fallback_project"
).repository_project
gate_result = import_module(
    "testSupport.harness.live_review.gate.result_verification_fixture"
).gate_result


"""
solid-name: test_saved_repository_bindings_are_verified_without_compiler_ids
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies typed saved repository inspection bindings through the public gate verifier without compiler identity assumptions.
"""


def test_saved_repository_bindings_are_verified_without_compiler_ids(
    repository_project, gate_result
):
    project = repository_project
    (inspection,) = project.inspections
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    verifier, directory = gate_result([actual])
    verifier.verify(directory, "")


"""
solid-name: test_mixed_compiler_and_repository_bindings_remain_supported
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies saved mixed-provider binding identities through the same gate expectation checks.
"""


def test_mixed_compiler_and_repository_bindings_remain_supported(
    repository_project, gate_result
):
    project = repository_project
    (inspection,) = project.inspections
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    semantic = actual.value.model_copy(
        update={
            "resolution": SourceDeclarationSymbol(
                symbol_id="compiler:store", declaration_path=project.path
            ),
        }
    )
    verifier, directory = gate_result([actual.model_copy(update={"value": semantic})])
    verifier.verify(directory, "")


"""
solid-name: test_same_repository_binding_is_not_distinct_because_its_hash_differs
solid-category: unit-test
solid-spec: [SPEC-075]
solid-description: Verifies uniqueness remains about declaration identity rather than differing hash or evidence metadata.
"""


def test_same_repository_binding_is_not_distinct_because_its_hash_differs(
    repository_project, gate_result
):
    project = repository_project
    (inspection,) = project.inspections
    with project.sessions().open(project.snapshot, project.root) as parser:
        actual = parser.parse(inspection)
    same_binding = actual.contract.model_copy(
        update={
            "resolution": actual.value.resolution.model_copy(
                update={"content_sha256": "0" * 64}
            ),
        }
    )
    verifier, directory = gate_result(
        [actual.model_copy(update={"contract": same_binding})]
    )
    with pytest.raises(AssertionError):
        verifier.verify(directory, "")
