"""Checks classification collections through an injected record matcher."""

from collections.abc import Callable

"""
solid-name: LiveReviewRecordAssertions
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Verifies complete, unambiguous classification record sets against fixture expectations.
"""


class LiveReviewRecordAssertions:
    def __init__(self, case, matches: Callable[[dict, dict, str], bool]) -> None:
        self._case = case
        self._matches = matches

    def verify(self, document, check, actual) -> None:
        self._case.assertEqual(len(actual), len(check.expected))
        remaining = list(actual)
        for expected in check.expected:
            matches = [
                record
                for record in remaining
                if self._matches(record, expected, document["source"])
            ]
            self._case.assertEqual(
                len(matches), 1, f"Expected {expected}; records: {remaining}"
            )
            remaining.remove(matches[0])
