"""Defines the backend-neutral live workflow-catalog contract."""

import unittest
from pathlib import Path

from workflow_catalog_e2e.contract_factory import CatalogContractFactory

from testSupport.harness.session.live_test_base import LiveTestBase

"""
solid-name: WorkflowCatalogE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies nested workflow discovery through the selected live backend.
"""


class WorkflowCatalogE2ELiveBase(LiveTestBase, unittest.TestCase):
    __test__ = False

    def test_combined_workflow_resolves_nested_packages_by_id(self) -> None:
        CatalogContractFactory().make(
            self,
            self.live_session_runner(),
            Path(__file__).resolve().parents[4],
            self.MODEL_PROFILE,
            self.parent_session_id,
            self.FLOW_START_TOOL,
            self.ALLOWED_FLOW_TOOLS,
        )()
