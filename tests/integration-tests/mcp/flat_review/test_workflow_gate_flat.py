import json
import unittest

import pytest
from flat_review.gate_capture import WorkflowGateCapture

pytestmark = pytest.mark.usefixtures("isolated_configuration_home")


"""
solid-name: TestWorkflowGateFlat
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies workflow mode supplies a flat checklist through the prospective write gate.
"""


class TestWorkflowGateFlat(unittest.TestCase):
    def test_workflow_gate_uses_flat_without_a_format_override(self) -> None:
        prompt = WorkflowGateCapture().capture(self)
        self.assertIn("store as? MemoryCatalogStore", prompt)
        self.assertIn("CatalogService", prompt)
        schema, _ = json.JSONDecoder().raw_decode(prompt[prompt.rfind("\n{") + 1 :])
        self.assertIn("submissions", schema["properties"])
        self.assertIn("submissions", schema["required"])
        self.assertIn("Review checklist:", prompt)
