"""Defines the existing backend-neutral flow protocol test entry points."""

from __future__ import annotations

import sys
import unittest
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import ClassVar

from testSupport.harness.session.live_session_running import LiveSessionRunning
from testSupport.harness.session.live_test_base import LiveTestBase
from testSupport.harness.session.protocol_checking import LiveProtocolChecking

_HARNESS_DIR = Path(__file__).resolve().parents[4] / "testSupport/harness"
_MCP_SERVER = Path(__file__).resolve().parents[4] / "mcp-server"
_MCP_HEALTH_CONFIG = _MCP_SERVER / "health/config"
for _directory in (_HARNESS_DIR, _MCP_SERVER, _MCP_HEALTH_CONFIG):
    if str(_directory) not in sys.path:
        sys.path.insert(0, str(_directory))
from flow_e2e.contract_factory import FlowEngineContractFactory

_PROJECT_ROOT = _MCP_SERVER.parent
_CREATE_CONTRACT = partial(FlowEngineContractFactory().make)
"""
solid-name: FlowEngineE2ELiveBase
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates live flow protocol verification.
"""


class FlowEngineE2ELiveBase(LiveTestBase, unittest.TestCase):
    __test__ = False
    _create: Callable[
        [unittest.TestCase, LiveSessionRunning, Path, str, str, str, str],
        LiveProtocolChecking,
    ]
    _contract: LiveProtocolChecking
    MODEL_PROFILE: ClassVar[str]
    FLOW_START_TOOL: ClassVar[str]

    def __init__(
        self,
        methodName: str = "runTest",
        *,
        create: Callable[
            [unittest.TestCase, LiveSessionRunning, Path, str, str, str, str],
            LiveProtocolChecking,
        ] = _CREATE_CONTRACT,
    ) -> None:
        unittest.TestCase.__init__(self, methodName)
        self._create = create

    def setUp(self) -> None:
        self._contract = self._create(
            self,
            self.live_session_runner(),
            _PROJECT_ROOT,
            self.MODEL_PROFILE,
            self.parent_session_id,
            self.FLOW_START_TOOL,
            self.ALLOWED_FLOW_TOOLS,
        )
        self._contract.verify("prepare")

    def test_flow_satisfies_contract(self, scenario: str) -> None:
        self._contract.verify(scenario)
