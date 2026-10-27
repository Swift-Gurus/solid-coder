"""
solid-name: TestLiveRuleContracts
solid-category: unit-test
solid-description: Keeps live rule metrics aligned with their deterministic workflow contracts.
"""

import unittest
from importlib import import_module

from workflows.review.rules.lsp import test_lsp_validation_flow as lsp_deterministic
from workflows.review.rules.lsp import test_lsp_validation_live as lsp_live
from workflows.review.rules.ocp import test_ocp_validation_flow as ocp_deterministic
from workflows.review.rules.ocp import test_ocp_validation_live as ocp_live

unit_testing_deterministic = import_module(
    "workflows.review.rules.unit-testing.test_unit_testing_validation_flow"
)
unit_testing_live = import_module(
    "workflows.review.rules.unit-testing.test_unit_testing_validation_live"
)
from workflows.support.rule_metric_result_expectation import RuleMetricResultExpectation
from workflows.support.rule_validation_e2e_live_base import RuleValidationE2ELiveBase
from workflows.support.rule_validation_scenario import RuleValidationScenario


class TestLiveRuleContracts(unittest.TestCase):
    def test_unit_testing_live_metrics_match_the_deterministic_contract(self) -> None:
        self._assert_metric_contract(
            unit_testing_deterministic.TestUnitTestingValidationFlow.SCENARIO,
            unit_testing_live.TestCodexUnitTestingValidationLive(),
        )

    def test_ocp_live_metrics_match_the_deterministic_contract(self) -> None:
        self._assert_metric_contract(
            ocp_deterministic.TestOCPValidationFlow.SCENARIO,
            ocp_live.TestCodexOCPValidationLive(),
        )

    def test_lsp_live_metrics_match_the_deterministic_contract(self) -> None:
        self._assert_metric_contract(
            lsp_deterministic.TestLSPValidationFlow.SCENARIO,
            lsp_live.TestCodexLSPValidationLive(),
        )

    def _assert_metric_contract(
        self,
        scenario: RuleValidationScenario,
        case: RuleValidationE2ELiveBase,
    ) -> None:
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

        self.assertEqual(case._validation_expectation().metrics, expected)
