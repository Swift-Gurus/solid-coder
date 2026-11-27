import json
import unittest

from argument_validation.checked_tool_fixture_factory import CheckedToolFixtureFactory

"""
solid-name: TestMcpCallMetadata
solid-category: unit-test
solid-description: Verifies valid MCP invocations retain their call metadata.
"""


class TestMcpCallMetadata(unittest.TestCase):
    def test_valid_call_retains_its_call_metadata(self) -> None:
        case = CheckedToolFixtureFactory().make()
        case.handler.side_effect = lambda value: (
            case.boundary.server.get_current_call_meta()
        )
        result = case.boundary.client.call(
            "checked", {"value": 1}, {"session": "test"}
        )["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(json.loads(result["content"][0]["text"]), {"session": "test"})
        case.handler.assert_called_once_with(value=1)
