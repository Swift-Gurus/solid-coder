"""Checks that metric explanations come from their classification records."""

from collections.abc import Callable

"""
solid-name: LiveReviewMetricInfoAssertions
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies classification-derived metric explanations.
"""


class LiveReviewMetricInfoAssertions:
    def __init__(self, case, values: Callable[[object, str], list]) -> None:
        self._case = case
        self._values = values

    def verify(self, document, check, actual) -> None:
        selected = (
            [record for record in actual if record.get(check.nonempty_field)]
            if check.nonempty_field
            else actual
        )
        selected = selected or actual
        if selected:
            expected = {
                field: "\n".join(
                    f"{record['location']}: {record[field]}" for record in selected
                )
                for field in ("reasoning", "evidence")
            }
        else:
            fallback = self._values(document, check.other)
            self._case.assertEqual(len(fallback), 1)
            expected = fallback[0]
        metrics = [
            metric
            for metric in document["rule"]["metrics"]
            if metric["observation_id"] == check.expected
        ]
        self._case.assertEqual(len(metrics), 1)
        self._case.assertEqual(metrics[0]["additional_info"], expected)
        self._case.assertIsNotNone(metrics[0].get("derivation"))
