"""Selects fixture check values from saved review evidence."""

from collections.abc import Callable
from dataclasses import MISSING
from typing import Any

from testSupport.harness.live_review.assertions.check import LiveReviewCheck

"""
solid-name: LiveReviewValueSelector
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Selects expected values and record identities from review evidence.
"""


class LiveReviewValueSelector:
    def __init__(self, values: Callable[[object, str], list]) -> None:
        self._values = values

    def select(self, document: dict, check: LiveReviewCheck) -> Any:
        values = self._values(document, check.path)
        if check.op == "absent":
            return [value for value in values if value is not MISSING]
        if any(value is MISSING for value in values):
            raise AssertionError(f"Missing expected path: {check.path}")
        if not values:
            parents = self._values(document, check.path.split("/*", 1)[0])
            empty_collection = bool(parents) and all(
                isinstance(parent, (list, dict)) and not parent for parent in parents
            )
            if "*" not in check.path or not empty_collection:
                raise AssertionError(f"Missing expected path: {check.path}")
        actual = (
            values
            if "*" in check.path.split("/")
            else values[0]
            if len(values) == 1
            else values
        )
        if check.nonempty_field and check.op != "metric_info":
            actual = [record for record in actual if record[check.nonempty_field]]
        if check.fields:
            actual = [
                {
                    field: sorted(record[field])
                    if isinstance(record[field], list)
                    else record[field]
                    for field in check.fields
                }
                for record in actual
            ]
        if check.key:
            keys = [record[check.key] for record in actual]
            if len(keys) != len(set(keys)):
                raise AssertionError("Duplicate record identities")
            actual = {
                record[check.key]: {
                    key: value for key, value in record.items() if key != check.key
                }
                for record in actual
            }
        return actual
