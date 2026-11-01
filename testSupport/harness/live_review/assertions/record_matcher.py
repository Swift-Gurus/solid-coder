"""Matches classification fields through an injected location resolver."""

from collections.abc import Callable

"""
solid-name: LiveReviewRecordMatcher
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Matches expected classification fields independently of test execution.
"""


class LiveReviewRecordMatcher:
    def __init__(self, location_matches: Callable[[dict, str, str], bool]) -> None:
        self._location_matches = location_matches

    def matches(self, record: dict, expected: dict, source: str) -> bool:
        for key, value in expected.items():
            if key == "location_contains":
                if not self._location_matches(record, value, source):
                    return False
            elif key.endswith("_contains"):
                if value not in record.get(key.removesuffix("_contains"), []):
                    return False
            elif record.get(key) != value:
                return False
        return True
