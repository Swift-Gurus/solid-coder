"""Defines the backend-neutral live flow-session scoping contract."""

import unittest
from pathlib import Path

from flow_session_scoping.contract_factory import FlowScopingContractFactory

from testSupport.harness.session.live_test_base import LiveTestBase

"""
solid-name: FlowSessionScopingE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies flows belong to their spawned model session.
"""


class FlowSessionScopingE2ELiveBase(LiveTestBase, unittest.TestCase):
    __test__ = False

    def test_run_state_matches_child_session_id(self) -> None:
        FlowScopingContractFactory().make(
            self,
            self.live_session_runner(),
            Path(__file__).resolve().parents[4],
            self.MODEL_PROFILE,
            self.parent_session_id,
            self.FLOW_START_TOOL,
            self.ALLOWED_FLOW_TOOLS,
        )()
