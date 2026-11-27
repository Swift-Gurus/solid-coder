"""
solid-name: test_hook_event_reader
solid-category: unit-test
solid-description: Validates hook event parsing with error logging and graceful handling of invalid input.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server"))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "mcp-server" / "hooks"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "testSupport/mcp-server"))

from harness.serialization.json_loading import JsonLoader
from hooks.stop.mocks.stop_handler_doubles import StubEventSource
from on_stop import HookEventReader

"""
solid-name: TestHookEventEmptyInputReturnsEmptyDict
solid-category: unit-test
solid-description: Verifies empty Stop-hook input is handled safely.
"""


class TestHookEventEmptyInputReturnsEmptyDict(unittest.TestCase):
    def test_empty_input_returns_empty_dict(self):
        reader = HookEventReader(parser=JsonLoader(), source=StubEventSource("   "))

        self.assertEqual(reader.read(), {})
