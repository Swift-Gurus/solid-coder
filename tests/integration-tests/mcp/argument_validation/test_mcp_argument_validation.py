import unittest

from argument_validation.checked_tool_fixture_factory import CheckedToolFixtureFactory

"""
solid-name: TestMcpArgumentValidation
solid-category: unit-test
solid-description: Verifies MCP input contracts reject invalid arguments and preserve valid ones.
"""


class TestMcpArgumentValidation(unittest.TestCase):
    def setUp(self) -> None:
        self.case = CheckedToolFixtureFactory().make()
        self.client = self.case.boundary.client

    def test_missing_required_argument_is_rejected_before_dispatch(self) -> None:
        result = self.client.call("checked", {})["result"]
        self.assertTrue(result["isError"])
        self.assertTrue(result["content"][0]["text"].startswith("Rejected:"))
        self.assertIn("value", result["content"][0]["text"])
        self.case.handler.assert_not_called()

    def test_wrong_argument_type_is_rejected_before_dispatch(self) -> None:
        result = self.client.call("checked", {"value": "wrong"})["result"]
        self.assertTrue(result["isError"])
        self.assertIn("value", result["content"][0]["text"])
        self.case.handler.assert_not_called()

    def test_existing_permissive_schema_is_not_implicitly_closed(self) -> None:
        result = self.client.call("checked", {"value": 1, "other": 2})["result"]
        self.assertFalse(result["isError"])
        self.case.handler.assert_called_once_with(value=1, other=2)

    def test_non_object_arguments_receive_schema_rejection(self) -> None:
        response = self.client.request(
            "tools/call", {"name": "checked", "arguments": [1]}
        )
        result = response["result"]
        self.assertTrue(result["isError"])
        self.assertTrue(result["content"][0]["text"].startswith("Rejected:"))
        self.case.handler.assert_not_called()
