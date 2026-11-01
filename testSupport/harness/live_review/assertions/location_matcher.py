"""Matches classification locations to declarations in a fixture."""

import re

"""
solid-name: LiveReviewLocationMatcher
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Resolves classification locations against fixture test declarations.
"""


class LiveReviewLocationMatcher:
    def __init__(self) -> None:
        self._declarations = re.compile(r"\bfunc\s+(test\w+)\s*\(")
        self._line = re.compile(r"(?::|line\s+)(\d+)")

    def matches(self, record: dict, name: str, source: str) -> bool:
        location = record.get("location", "")
        declarations = [
            (match.group(1), source.count("\n", 0, match.start()) + 1)
            for match in self._declarations.finditer(source)
        ]
        if any(declared in location for declared, _ in declarations):
            return name in location
        line = self._line.search(location)
        if line:
            number = int(line.group(1))
            return any(
                declared == name
                and start - 1 <= number
                and (
                    index + 1 == len(declarations)
                    or number < declarations[index + 1][1] - 1
                )
                for index, (declared, start) in enumerate(declarations)
            )
        return name in location or name in record.get("evidence", "")
