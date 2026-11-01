"""Defines fixture-owned live-review assertions."""

from dataclasses import dataclass, field
from typing import Any, Literal

"""
solid-name: LiveReviewCheck
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Represents expected values, classification records and evidence relationships for a live review fixture.
"""


@dataclass(frozen=True)
class LiveReviewCheck:
    path: str
    op: Literal[
        "equals",
        "count",
        "nonempty",
        "absent",
        "contains",
        "excludes",
        "same_as",
        "before",
        "records",
        "metric_info",
        "grounded",
        "unique",
    ]
    expected: Any = None
    other: str | None = None
    nonempty_field: str | None = None
    fields: list[str] = field(default_factory=list)
    key: str | None = None
