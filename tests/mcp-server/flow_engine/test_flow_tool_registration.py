"""Verifies workflow tool registration preserves the public contract."""

import unittest
from unittest.mock import Mock

from common.mcp_meta import COMPLETE_FLOW_OUTPUT
from flow_engine.flow_tool_registration import FlowToolRegistration
from pipeline.tool_callables_building import ToolCallablesBuilding
from tool.registration.tool_registering import ToolRegistering

"""
solid-name: TestFlowToolRegistration
solid-category: unit-test
solid-description: Verifies the workflow tool inventory and registration metadata.
"""


class TestFlowToolRegistration(unittest.TestCase):
    def test_registers_only_start_and_next_with_existing_metadata(self) -> None:
        registry = Mock(spec=ToolRegistering)
        provider = Mock(spec=ToolCallablesBuilding)
        handlers = {
            "flow_start": Mock(),
            "flow_next": Mock(),
            "flow_status": Mock(),
            "flow_clear_lock": Mock(),
        }
        provider.build.return_value = handlers

        FlowToolRegistration(registry, provider).register_all()

        provider.build.assert_called_once_with()
        self.assertEqual(
            [entry.args[0] for entry in registry.register.call_args_list],
            ["flow_start", "flow_next"],
        )
        for entry in registry.register.call_args_list:
            self.assertIs(entry.args[3], handlers[entry.args[0]])
            self.assertEqual(entry.kwargs["meta"], COMPLETE_FLOW_OUTPUT)
            self.assertIn('fork_turns="none"', entry.args[1])
            self.assertIn("exact issued flow_start call", entry.args[1])
