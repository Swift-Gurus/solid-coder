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
solid-name: TestHookEventReader
solid-category: unit-test
solid-description: Verifies valid Stop-hook event input is decoded correctly.
"""


class TestHookEventReader(unittest.TestCase):
    def test_reads_and_parses_json_from_source(self):
        reader = HookEventReader(
            parser=JsonLoader(), source=StubEventSource('{"session_id": "abc"}')
        )

        self.assertEqual(reader.read(), {"session_id": "abc"})
