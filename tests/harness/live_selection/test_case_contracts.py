"""Checks consolidated live coverage without executing model sessions."""

import inspect
import unittest
from pathlib import Path
from unittest.mock import patch

import pytest

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.catalog import LiveCaseCatalog
from testSupport.harness.live_selection.runner import run_case
from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def catalog():
    return LiveCaseCatalog(ROOT, ModelProfileLoader(ROOT, HookUtilsTomlLoader()))


def test_default_gate_matrix_is_shared_across_profiles(catalog):
    codex = catalog.cases("live_gate", "codex")
    claude = catalog.cases("live_gate", "claude")
    assert {case.id for case in codex} == {
        "gate:legacy:fixture-1",
        "gate:legacy:fixture-2",
        "gate:workflow:fixture-1",
        "gate:workflow:fixture-2",
    }
    assert [
        (case.id, case.case_type, case.fixture, case.configuration) for case in codex
    ] == [
        (case.id, case.case_type, case.fixture, case.configuration) for case in claude
    ]
    assert len({case.case_type for case in codex}) == 1
    assert {
        (
            case.configuration["HEALTH_CHECK_MODE"],
            case.configuration["EXPECTED_DECISION"],
        )
        for case in codex
    } == {
        ("legacy", "allow"),
        ("legacy", "deny"),
        ("workflow", "allow"),
        ("workflow", "deny"),
    }
    assert {case.id for case in catalog.default_cases("codex")} == {
        *(case.id for case in codex),
        "stop:production-child",
    }
    assert [case.id for case in catalog.default_cases("claude")] == [
        case.id for case in claude
    ]


@pytest.mark.parametrize("mode", ["session", "subagent"])
def test_parallel_review_reuses_gate_fixtures_and_expectations(catalog, mode):
    gate_cases = {
        case.fixture: case
        for case in catalog.cases("live_gate", "codex")
        if case.configuration["HEALTH_CHECK_MODE"] == "workflow"
    }
    cases = {
        case.fixture: case
        for case in catalog.cases("live_protocol_debug", "codex")
        if case.id.startswith(f"gate:parallel-{mode}:")
    }
    assert cases.keys() == gate_cases.keys()
    for fixture, case in cases.items():
        gate = gate_cases[fixture]
        assert case.case_type is gate.case_type
        assert case.workflow == "solid-file-review-parallel"
        assert case.configuration["PARALLEL_DELEGATE"] == mode
        assert (
            case.configuration["EXPECTATION_PATHS"]
            == gate.configuration["EXPECTATION_PATHS"]
        )


@pytest.mark.parametrize(
    "category",
    ["live_gate", "live_rule_debug", "live_protocol_debug", "live_benchmark"],
)
def test_configured_cases_preserve_resolvable_contracts_and_fixtures(catalog, category):
    cases = catalog.cases(category, "codex")
    assert cases
    assert len({case.id for case in cases}) == len(cases)
    for case in cases:
        assert not inspect.isabstract(case.case_type), case.id
        assert callable(getattr(case.case_type, case.method)), case.id
        assert case.fixture is None or case.fixture.is_file(), case.id
        assert case.setup_fixture is None or case.setup_fixture.is_file(), case.id
        paths = case.configuration.get("EXPECTATION_PATHS", ())
        workflows = case.configuration.get("WORKFLOWS") or (None,) * len(paths)
        for workflow, path in zip(workflows, paths, strict=True):
            expected = LiveReviewExpectationLoader().load(path, workflow)
            assert expected.rule is not None or expected.checks or expected.decision


def test_test1_classifications_share_one_runner(catalog):
    cases = catalog.cases("live_rule_debug", "codex", "unit-testing")
    baseline = next(case for case in cases if case.fixture.stem == "fixture-1")
    expected = LiveReviewExpectationLoader().load(
        baseline.configuration["EXPECTATION_PATHS"][0], "unit-testing"
    )
    assert (
        next(
            metric.value
            for metric in expected.rule.metrics
            if metric.metric_id == "TEST-1"
        )
        == 1
    )
    assert len(cases) == 16
    assert len({case.case_type for case in cases}) == 1
    assert all(
        case.method == "runTest" and case.execution == "aggregate" for case in cases
    )


def test_test2_uses_same_three_cases_for_either_backend(catalog):
    first = catalog.cases("live_rule_debug", "codex", "unit-testing-test-2")
    second = catalog.cases("live_rule_debug", "claude", "unit-testing-test-2")
    assert {case.id for case in first} == {case.id for case in second}
    assert len(first) == 3
    assert all(
        case.method == "runTest" and case.execution == "aggregate" for case in first
    )


def test_backend_neutral_srp_benchmark_retains_claude_coverage(catalog):
    cases = catalog.cases("live_benchmark", "claude")
    assert len(cases) == 1
    assert "srp_single_prompt_validation" in cases[0].id


def test_extension_and_definition_are_independent_primary_sources(catalog):
    cases = catalog.cases("live_rule_debug", "codex", "isp")
    assert {case.fixture.name for case in cases} == {
        "CustomerOperations+Tax.swift",
        "CustomerOperations.swift",
    }
    assert len({case.fixture.parent for case in cases}) == 1
    assert all(case.setup_fixture is None for case in cases)


def test_frontmatter_retains_all_three_fixture_expectations(catalog):
    cases = catalog.cases("live_rule_debug", "codex", "frontmatter")
    values = {
        case.fixture.stem: [
            metric.value
            for metric in LiveReviewExpectationLoader()
            .load(case.configuration["EXPECTATION_PATHS"][0], "frontmatter")
            .rule.metrics
        ]
        for case in cases
    }
    assert values == {
        "fixture-1": [1, 0, 0, 0, 0],
        "fixture-2": [0, 1, 1, 1, 1],
        "fixture-3": [0, 0, 0, 0, 0],
    }


@pytest.mark.parametrize("name", ["codex", "claude"])
def test_runner_preserves_unittest_class_lifecycle(catalog, name):
    profile = ModelProfileLoader(ROOT, HookUtilsTomlLoader()).load(name)
    invocation = unittest.FunctionTestCase(lambda: None)
    case = LiveCaseDefinition(
        "probe",
        "live_gate",
        None,
        None,
        case_builder=lambda definition, selected: invocation,
    )
    with (
        patch.object(unittest.FunctionTestCase, "setUpClass") as prepare,
        patch.object(unittest.FunctionTestCase, "tearDownClass") as cleanup,
    ):
        run_case(case, profile, None)
    prepare.assert_called_once_with()
    cleanup.assert_called_once_with()
