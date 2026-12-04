import json
import unittest

from argument_validation.checked_tool_fixture_factory import CheckedToolFixtureFactory

"""
solid-name: TestMcpToolFailures
solid-category: unit-test
solid-description: Verifies MCP tool failures retain their existing error contracts.
"""


class TestMcpToolFailures(unittest.TestCase):
    def setUp(self) -> None:
        self.case = CheckedToolFixtureFactory().make()

    def test_unknown_tool_retains_rpc_error(self) -> None:
        response = self.case.boundary.client.call("unknown", {})
        self.assertEqual(response["error"]["code"], -32601)
        self.case.handler.assert_not_called()

    def test_genuine_handler_exception_retains_existing_error(self) -> None:
        self.case.handler.side_effect = RuntimeError("handler failure")
        result = self.case.boundary.client.call("checked", {"value": 1})["result"]
        self.assertTrue(result["isError"])
        self.assertEqual(
            json.loads(result["content"][0]["text"]), {"error": "handler failure"}
        )
        self.assertEqual(
            result["structuredContent"],
            {"code": "solid-coder.handler-failure", "error": "handler failure"},
        )
        self.case.handler.assert_called_once_with(value=1)
