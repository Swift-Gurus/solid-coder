import unittest

from testSupport.harness.live_review.assertions.check import LiveReviewCheck
from testSupport.harness.live_review.assertions.metric_info_assertions import (
    LiveReviewMetricInfoAssertions,
)
from testSupport.harness.live_review.assertions.path import LiveReviewPath

"""
solid-name: TestLiveReviewMetricInfo
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies classification-derived metric explanations.
"""


class TestLiveReviewMetricInfo(unittest.TestCase):
    def setUp(self) -> None:
        self.sut = LiveReviewMetricInfoAssertions(
            self, lambda document, path: LiveReviewPath(path).values(document)
        )

    def test_explanation_uses_fallback_for_empty_classification(self) -> None:
        info = {
            "reasoning": "No shared state.",
            "evidence": "Each test owns its value.",
        }
        document = {
            "fallback": info,
            "rule": {
                "metrics": [
                    {
                        "observation_id": "state",
                        "additional_info": info,
                        "derivation": {},
                    }
                ]
            },
        }
        check = LiveReviewCheck(
            path="/records", op="metric_info", expected="state", other="/fallback"
        )
        self.sut.verify(document, check, [])
        document["rule"]["metrics"][0]["additional_info"] = {
            "reasoning": "Counted zero.",
            "evidence": "No matched indexes.",
        }
        with self.assertRaises(AssertionError):
            self.sut.verify(document, check, [])

    def test_explanation_uses_records_before_fallback(self) -> None:
        record = {
            "location": "Example.value",
            "reasoning": "Value is shared.",
            "evidence": "static var value",
            "violations": ["SHARED"],
        }
        info = {
            field: f"{record['location']}: {record[field]}"
            for field in ("reasoning", "evidence")
        }
        document = {
            "fallback": {"reasoning": "Fallback", "evidence": "Fallback"},
            "rule": {
                "metrics": [
                    {
                        "observation_id": "state",
                        "additional_info": info,
                        "derivation": {},
                    }
                ]
            },
        }
        self.sut.verify(
            document,
            LiveReviewCheck(
                path="/records",
                op="metric_info",
                expected="state",
                other="/fallback",
                nonempty_field="violations",
            ),
            [record],
        )
