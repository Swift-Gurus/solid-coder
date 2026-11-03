"""Defines the backend-neutral co-located metric protocol contract."""

import unittest
from pathlib import Path

import pytest
from co_located_metric_e2e.contract_factory import CoLocatedMetricContractFactory

from testSupport.harness.session.live_test_base import LiveTestBase

pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]

"""
solid-name: CoLocatedMetricE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies co-located metric derivation through the selected live backend.
"""


class CoLocatedMetricE2ELiveBase(LiveTestBase, unittest.TestCase):
    __test__ = False

    def test_metric_contract(self, scenario: str) -> None:
        CoLocatedMetricContractFactory().make(
            self,
            self.live_session_runner(),
            Path(__file__).resolve().parents[4],
            self.MODEL_PROFILE,
            self.parent_session_id,
            self.ALLOWED_FLOW_TOOLS,
            self.flow_execution_instruction,
        ).verify(scenario)
