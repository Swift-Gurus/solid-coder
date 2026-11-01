"""Checks scalar and collection expectations against saved review values."""

from collections.abc import Callable

"""
solid-name: LiveReviewValueAssertions
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies expected values, collection sizes and ordering relationships in live-review evidence.
"""


class LiveReviewValueAssertions:
    def __init__(self, case, values: Callable[[object, str], list]) -> None:
        self._case = case
        self._values = values

    def verify(self, document, check, actual) -> None:
        operations = {
            "equals": lambda: self._case.assertEqual(actual, check.expected),
            "unique": lambda: self._case.assertEqual(len(actual), len(set(actual))),
            "count": lambda: self._case.assertEqual(len(actual), check.expected),
            "absent": lambda: self._case.assertEqual(actual, []),
            "nonempty": lambda: self._nonempty(actual, "*" in check.path),
            "contains": lambda: self._membership(actual, check.expected, True),
            "excludes": lambda: self._membership(actual, check.expected, False),
            "same_as": lambda: self._same_as(document, actual, check.other),
            "before": lambda: self._before(document, actual, check.other),
        }
        operations[check.op]()

    def _nonempty(self, actual, projection: bool) -> None:
        if not projection:
            self._case.assertTrue(actual)
        for value in actual if isinstance(actual, list) else [actual]:
            self._case.assertTrue(value.strip() if isinstance(value, str) else value)

    def _membership(self, actual, expected, present: bool) -> None:
        for item in expected:
            (self._case.assertIn if present else self._case.assertNotIn)(item, actual)

    def _same_as(self, document, actual, path) -> None:
        other = self._values(document, path)
        self._case.assertTrue(other, f"Missing correlation target: {path}")
        self._case.assertEqual(actual, other if "*" in path.split("/") else other[0])

    def _before(self, document, actual, path) -> None:
        other = self._values(document, path)
        self._case.assertTrue(other)
        self._case.assertLess(
            document["events"].index(actual),
            min(document["events"].index(event) for event in other),
        )
