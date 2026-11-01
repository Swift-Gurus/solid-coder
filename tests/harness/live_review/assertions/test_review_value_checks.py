import unittest

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.check_assertions import (
    LiveReviewCheckAssertions,
)
from testSupport.harness.live_review.assertions.path import LiveReviewPath
from testSupport.harness.live_review.assertions.value_assertions import (
    LiveReviewValueAssertions,
)
from testSupport.harness.live_review.assertions.value_selector import (
    LiveReviewValueSelector,
)

"""
solid-name: TestLiveReviewValueChecks
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies required classification values.
"""


class TestLiveReviewValueChecks(unittest.TestCase):
    def setUp(self) -> None:
        query = lambda document, path: LiveReviewPath(path).values(document)
        values = LiveReviewValueSelector(query)
        self.sut = LiveReviewCheckAssertions(
            values.select,
            {
                name: LiveReviewValueAssertions(self, query)
                for name in ("nonempty", "unique")
            },
        )

    def test_projection_rejects_missing_reasoning_in_present_records(self) -> None:
        document = {
            "records": [{"location": "Example.testValue()", "evidence": "value"}]
        }
        with self.assertRaises(AssertionError):
            self.sut.verify(
                document, LiveReviewCheck(path="/records/*/reasoning", op="nonempty")
            )

    def test_projection_rejects_duplicate_locations(self) -> None:
        with self.assertRaises(AssertionError):
            self.sut.verify(
                {"locations": ["Suite.value", "Suite.value"]},
                LiveReviewCheck(path="/locations", op="unique"),
            )

    def test_projection_rejects_reasoning_missing_from_one_record(self) -> None:
        document = {"records": [{"reasoning": "Explains the classification"}, {}]}
        with self.assertRaises(AssertionError):
            self.sut.verify(
                document, LiveReviewCheck(path="/records/*/reasoning", op="nonempty")
            )
