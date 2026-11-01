import unittest

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.location_matcher import (
    LiveReviewLocationMatcher,
)
from testSupport.harness.live_review.assertions.record_assertions import (
    LiveReviewRecordAssertions,
)
from testSupport.harness.live_review.assertions.record_matcher import (
    LiveReviewRecordMatcher,
)

"""
solid-name: TestLiveReviewRecordChecks
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies complete classification record matching.
"""


class TestLiveReviewRecordChecks(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = LiveReviewRecordAssertions(
            self, LiveReviewRecordMatcher(LiveReviewLocationMatcher().matches).matches
        )

    def test_match_rejects_duplicate_records_for_distinct_tests(self) -> None:
        records = [{"location": "Example.testOne()"}, {"location": "Example.testOne()"}]
        check = LiveReviewCheck(
            path="/records",
            op="records",
            expected=[
                {"location_contains": "testOne"},
                {"location_contains": "testTwo"},
            ],
        )
        with self.assertRaises(AssertionError):
            self.sut.verify({"source": ""}, check, records)

    def test_match_accepts_parentheses_in_qualified_locations(self) -> None:
        records = [{"location": "Example.testOne()", "test_type": "UNIT"}]
        self.sut.verify(
            {"source": ""},
            LiveReviewCheck(
                path="/records",
                op="records",
                expected=[{"location_contains": "testOne", "test_type": "UNIT"}],
            ),
            records,
        )
