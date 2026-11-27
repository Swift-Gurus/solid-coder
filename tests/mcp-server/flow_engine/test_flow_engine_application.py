"""Verifies workflow application startup coordination."""

import unittest
from unittest.mock import Mock, call

from flow_engine.application import FlowEngineApplication
from flow_engine.workflow_tools_registering import WorkflowToolsRegistering
from stdio.message_transport_running import MessageTransportRunning

"""
solid-name: TestFlowEngineApplication
solid-category: unit-test
solid-description: Verifies workflow registration precedes application execution.
"""


class TestFlowEngineApplication(unittest.TestCase):
    def setUp(self) -> None:
        self.server = Mock(spec=MessageTransportRunning)
        self.registration = Mock(spec=WorkflowToolsRegistering)
        self.calls = Mock()
        self.calls.attach_mock(self.registration, "registration")
        self.calls.attach_mock(self.server, "server")
        self.application = FlowEngineApplication(self.server, self.registration)

    def test_registers_before_running_transport(self) -> None:
        self.application.run()
        self.assertEqual(
            self.calls.mock_calls,
            [call.registration.register_all(), call.server.run()],
        )

    def test_registration_failure_prevents_transport_startup(self) -> None:
        self.registration.register_all.side_effect = RuntimeError("registration failed")
        with self.assertRaisesRegex(RuntimeError, "registration failed"):
            self.application.run()
        self.registration.register_all.assert_called_once_with()
        self.server.run.assert_not_called()
