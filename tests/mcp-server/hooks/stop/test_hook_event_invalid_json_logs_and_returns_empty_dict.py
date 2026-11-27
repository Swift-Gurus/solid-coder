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
from hooks.stop.mocks.stop_handler_doubles import RecordingLogger, StubEventSource
from on_stop import HookEventReader

"""
solid-name: TestHookEventInvalidJsonLogsAndReturnsEmptyDict
solid-category: unit-test
solid-description: Verifies malformed Stop-hook event input is rejected safely while recording diagnostic output.
"""


class TestHookEventInvalidJsonLogsAndReturnsEmptyDict(unittest.TestCase):
    def test_invalid_json_logs_and_returns_empty_dict(self):
        logger = RecordingLogger()
        reader = HookEventReader(
            parser=JsonLoader(), source=StubEventSource("not json"), logger=logger
        )

        self.assertEqual(reader.read(), {})
        self.assertEqual(len(logger.messages), 1)
