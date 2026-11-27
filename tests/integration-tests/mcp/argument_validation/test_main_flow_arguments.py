import unittest

from argument_validation.flow_argument_fixture_factory import FlowArgumentFixtureFactory

"""
solid-name: TestMainFlowArguments
solid-category: unit-test
solid-description: Verifies main workflow calls preserve optional continuation arguments.
"""


class TestMainFlowArguments(unittest.TestCase):
    def test_main_run_accepts_omitted_outputs_and_run_id(self) -> None:
        case = FlowArgumentFixtureFactory().make(self, isolated=False)
        response = case.boundary.client.call("flow_next", {})
        self.assertFalse(response["result"]["isError"])
        self.assertEqual(case.flow.flow_status().run_id, case.started.run_id)
        self.assertEqual(case.flow.flow_status().completed, [])

        response = case.boundary.client.call(
            "flow_next",
            {
                "outputs": {
                    case.started.steps[0].instance_id: {
                        "candidates": case.parameters["candidates"]
                    }
                }
            },
        )
        self.assertFalse(response["result"]["isError"])
        self.assertTrue(case.flow.flow_status().completed)
        self.assertEqual(case.flow.flow_status().run_id, case.started.run_id)
