"""Checks live fixture metrics against deterministic workflow contracts."""

from importlib import import_module
from pathlib import Path

import pytest

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.workflows.review.expectations.rule_metric_result_expectation import (
    RuleMetricResultExpectation,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)
from workflows.review.rules.lsp import test_lsp_validation_flow as lsp_deterministic
from workflows.review.rules.ocp import test_ocp_validation_flow as ocp_deterministic

unit_testing_deterministic = import_module(
    "workflows.review.rules.unit-testing.test_unit_testing_validation_flow"
)


"""
solid-name: test_live_rule_metrics_match_deterministic_contract
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies fixture-owned live metric expectations against deterministic unit-testing, OCP and LSP workflow contracts.
"""


@pytest.mark.parametrize(
    "workflow,scenario",
    [
        (
            "unit-testing",
            unit_testing_deterministic.TestUnitTestingValidationFlow.SCENARIO,
        ),
        ("ocp", ocp_deterministic.TestOCPValidationFlow.SCENARIO),
        ("lsp", lsp_deterministic.TestLSPValidationFlow.SCENARIO),
    ],
)
def test_live_rule_metrics_match_deterministic_contract(
    workflow: str, scenario: RuleValidationScenario
) -> None:
    root = Path(__file__).resolve().parents[3]
    path = (
        root
        / "testSupport/flow-engine/rules"
        / workflow
        / "expectations/fixture-1.json"
    )
    actual = LiveReviewExpectationLoader().load(path, workflow).rule
    expected = [
        RuleMetricResultExpectation(
            step_id=metric.step_id,
            metric_id=metric.metric_id,
            observation_id=metric.observation_id,
            value=metric.value,
            severity=metric.severity,
        )
        for metric in scenario.metrics
    ]
    assert actual.metrics == expected
