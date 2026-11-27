import unittest

from flat_review.fixture_factory import FlatReviewFixtureFactory
from flat_review.prompt_verification import FlatReviewPromptVerification

"""
solid-name: TestFlatReviewPrompt
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Verifies real analysis and scripted flat results accompany one shared workflow instruction section.
"""


class TestFlatReviewPrompt(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.prompt_verification = FlatReviewPromptVerification(self)

    def test_real_analysis_and_scripted_submission_use_shared_workflow_instructions(
        self,
    ) -> None:
        started = self.case.start()
        self.assertTrue(started["run_id"])
        prompt = started["instructions"]
        self.assertIn("store as? MemoryCatalogStore", prompt)
        self.assertIn(
            "Value: developer; Contract: developer; Destination: developer", prompt
        )
        before = self.case.flow.flow_status(started["run_id"])

        submission_id, remaining = self.case.submit_type_inspection(started)

        self.assertEqual(remaining["status"], "ready")
        after = self.case.flow.flow_status(started["run_id"])
        self.assertEqual(after.turn_count, before.turn_count + 1)
        self.assertNotIn(f"{submission_id}: target", remaining["instructions"])
        self.assertGreater(len(after.completed), len(before.completed))
        self.prompt_verification.verify(prompt, submission_id)
        self.assertEqual(
            prompt.count("## SRP-1: Verb Count"),
            1,
            "The real fixture must share one SRP section across CatalogService and CatalogReader",
        )
