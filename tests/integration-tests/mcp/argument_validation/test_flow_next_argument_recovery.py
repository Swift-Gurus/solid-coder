import unittest

from argument_validation.flow_argument_fixture_factory import FlowArgumentFixtureFactory
from harness.schema.json_schema_validating import JsonSchemaValidator
from serialization.jsonschema_error_formatter import format_schema_errors

from testSupport.harness.codex_protocol.mcp_result import CodexMcpResult

"""
solid-name: TestFlowNextArgumentRecovery
solid-category: unit-test
solid-description: Verifies registered workflow calls reject malformed arguments and recover in the same run.
"""


class TestFlowNextArgumentRecovery(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlowArgumentFixtureFactory().make(self)
        self.client = self.case.boundary.client
        self.run_id = self.case.started.run_id
        response = self.client.call(
            "flow_next",
            {
                "run_id": self.run_id,
                "outputs": {
                    self.case.started.steps[0].instance_id: {
                        "candidates": self.case.parameters["candidates"]
                    }
                },
            },
        )
        self.assertFalse(response["result"]["isError"])
        self.case.observed.flow_next.reset_mock()

    def test_registered_schema_rejects_the_saved_extra_argument(self) -> None:
        tools = self.client.request("tools/list", {})["result"]["tools"]
        schema = next(
            tool["inputSchema"] for tool in tools if tool["name"] == "flow_next"
        )
        result = JsonSchemaValidator(format_schema_errors).validate(
            schema, self.case.malformed_call
        )
        self.assertFalse(result.ok)
        self.assertIn("classify_stakeholders", "\n".join(result.errors))

    def test_rejected_envelope_and_aggregate_can_be_corrected_in_the_same_run(
        self,
    ) -> None:
        before = self.case.events.read_bytes()
        response = self.client.call(
            "flow_next", {**self.case.malformed_call, "run_id": self.run_id}
        )
        rejection = CodexMcpResult.model_validate(response["result"])
        text = "\n".join(item.text for item in rejection.content)
        self.assertTrue(rejection.is_error)
        self.assertTrue(text.startswith("Rejected:"), text)
        self.assertIn("classify_stakeholders", text)
        self.assertIn("not invoked", text)
        self.assertEqual(self.case.events.read_bytes(), before)
        self.case.observed.flow_next.assert_not_called()

        completed = self.case.flow.flow_status(self.run_id).completed
        response = self.client.call(
            "flow_next",
            {
                "run_id": self.run_id,
                "outputs": {
                    "classify_stakeholders": self.case.malformed_call[
                        "classify_stakeholders"
                    ]
                },
            },
        )
        text = "\n".join(
            item.text
            for item in CodexMcpResult.model_validate(response["result"]).content
        )
        self.assertIn("No assignments from this call were saved", text)
        self.assertEqual(self.case.flow.flow_status(self.run_id).completed, completed)
        for step, output in (
            ("inspect_candidate", "evidence"),
            ("classify_candidate", "assessment"),
        ):
            response = self.client.call(
                "flow_next",
                {
                    "run_id": self.run_id,
                    "outputs": {
                        candidate["id"]: {
                            "candidates": {step: {output: "Reviewed source"}}
                        }
                        for candidate in self.case.parameters["candidates"]
                    },
                },
            )
            result = CodexMcpResult.model_validate(response["result"])
            self.assertFalse(result.is_error)
        self.assertIn("Flow complete.", "\n".join(item.text for item in result.content))
        self.assertEqual(self.case.flow.flow_status(self.run_id).status, "done")

    def test_omitted_outputs_preserves_pending_work(self) -> None:
        completed = self.case.flow.flow_status(self.run_id).completed
        response = self.client.call("flow_next", {"run_id": self.run_id})
        self.assertFalse(response["result"]["isError"])
        self.assertEqual(self.case.flow.flow_status(self.run_id).completed, completed)
