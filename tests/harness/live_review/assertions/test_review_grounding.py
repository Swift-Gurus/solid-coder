import unittest

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.grounding_assertions import (
    LiveReviewGroundingAssertions,
)
from testSupport.harness.live_review.assertions.path import LiveReviewPath

"""
solid-name: TestLiveReviewGrounding
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies source-grounded classification evidence.
"""


class TestLiveReviewGrounding(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = LiveReviewGroundingAssertions(
            self, lambda document, path: LiveReviewPath(path).values(document)
        )

    def test_evidence_rejects_fragment_absent_from_source(self) -> None:
        document = {"source": "let value = 1", "evidence": "static var sharedValue"}
        with self.assertRaises(AssertionError):
            self.sut.verify(
                document,
                LiveReviewCheck(
                    path="/evidence", op="grounded", expected=["sharedValue"]
                ),
                document["evidence"],
            )
