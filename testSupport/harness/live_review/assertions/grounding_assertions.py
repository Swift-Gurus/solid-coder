"""Checks classification evidence against the selected fixture source."""

import re
from collections.abc import Callable

"""
solid-name: LiveReviewGroundingAssertions
solid-category: unit-testwhyy
solid-spec: [SPEC-039]
solid-description: Verifies source-grounded classification evidence.
"""


class LiveReviewGroundingAssertions:
    def __init__(self, case, values: Callable[[object, str], list]) -> None:
        self._case = case
        self._values = values

    def verify(self, document, check, actual) -> None:
        values = self._values(document, check.path)
        if check.other:
            values += self._values(document, check.other)
        evidence = re.sub(r"\s+|`", "", "\n".join(values))
        source = re.sub(r"\s+|`", "", document["source"])
        for fragment in check.expected:
            expected = re.sub(r"\s+|`", "", fragment)
            self._case.assertIn(expected, source)
            self._case.assertIn(expected, evidence)
