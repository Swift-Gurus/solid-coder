import re
import unittest

from flat_review.fixture_factory import FlatReviewFixtureFactory
from flat_review.retry_submission import FlatReviewRetrySubmission

"""
solid-name: TestFlatReviewRetry
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Verifies a partial flat review reports corrections without replaying previously supplied instructions.
"""


class TestFlatReviewRetry(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.submission = FlatReviewRetrySubmission(self.case)

    def test_partial_submission_reuses_instructions_for_rejected_and_missing_results(
        self,
    ) -> None:
        started = self.case.start()
        instruction = "## SRP-2: Cohesion Groups"
        self.assertIn(instruction, started["instructions"])
        before = self.case.flow.flow_status(started["run_id"])

        identities, remaining = self.submission.submit(started)

        self.assertEqual(remaining["status"], "ready")
        after = self.case.flow.flow_status(started["run_id"])
        self.assertEqual(after.turn_count, before.turn_count + 1)
        self.assertGreater(len(after.completed), len(before.completed))
        prompt = remaining["instructions"]
        self.assertNotRegex(prompt, rf"\b{identities['accepted']}\b")
        self.assertRegex(prompt, rf"\b{identities['rejected']}\b")
        self.assertRegex(prompt, rf"\b{identities['missing']}\b")
        self.assertIn("not of type 'array'", prompt)
        self.assertEqual(
            prompt.count(instruction),
            0,
            "The retry repeats SRP-2 instructions already supplied for the pending results",
        )

    def test_empty_submission_requests_still_supply_instructions(self) -> None:
        started = self.case.start()
        remaining = self.case.submit_results(started, [])
        self.assertIn("## SRP-2: Cohesion Groups", remaining["instructions"])

    def test_retry_holds_instructions_for_newly_ready_work(self) -> None:
        started = self.case.start()
        identifier = re.search(
            r"^- \[ \] (a\d+) · CatalogOperations · dry/generate_terms$",
            started["instructions"],
            re.MULTILINE,
        ).group(1)
        remaining = self.case.submit_results(
            started,
            [{"id": identifier, "result": {"generated_terms": ["catalog", "storage"]}}],
        )
        instruction = "Account for every repository candidate shown below."
        self.assertNotIn(instruction, started["instructions"])
        self.assertNotIn(instruction, remaining["instructions"])
        self.assertIn("current batch", remaining["instructions"])
        self.assertNotIn("## SRP-2: Cohesion Groups", remaining["instructions"])
