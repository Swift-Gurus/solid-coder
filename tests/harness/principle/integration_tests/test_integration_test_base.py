"""Checks legacy debugging cannot report false passes or launch before preflight."""

from pathlib import Path
from unittest.mock import patch

import pytest

from testSupport.harness.principle.integration_tests.base import IntegrationTestBase


def test_legacy_expectation_mismatch_is_a_failure():
    case = IntegrationTestBase()
    case.MODEL_PROFILE = "codex"
    with patch(
        "testSupport.harness.principle.integration_tests.base.HarnessFactory"
    ) as factory:
        factory.return_value.build.return_value.run.return_value = False

        with pytest.raises(AssertionError, match="expectation mismatch"):
            case._run_principle(Path("SRP"), "health")


def test_missing_expectations_fail_before_any_model_is_launched(tmp_path):
    case = IntegrationTestBase()
    case.MODEL_PROFILE = "codex"
    principles = [
        tmp_path / "references/principles/DRY",
        tmp_path / "references/principles/SRP",
    ]
    for principle in principles:
        source = tmp_path / "testSupport/flow-engine/rules" / principle.name.lower()
        (source / "fixtures").mkdir(parents=True)
        (source / "fixtures/fixture-1.swift").write_text("struct Fixture {}")
        (source / "expectations").mkdir()
    (
        tmp_path / "testSupport/flow-engine/rules/dry/expectations/fixture-1.json"
    ).write_text('{"findings": []}')

    with (
        patch(
            "testSupport.harness.principle.integration_tests.base._PROJECT_ROOT",
            tmp_path,
        ),
        patch.object(case, "_principles", return_value=principles),
        patch(
            "testSupport.harness.principle.integration_tests.base.HarnessFactory"
        ) as factory,
    ):
        with pytest.raises(RuntimeError, match="Missing expectation file"):
            case.run_flow("health")

        factory.assert_not_called()
