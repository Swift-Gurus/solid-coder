"""Carries the observed legacy comparison outcome."""

from dataclasses import dataclass

from pydantic import BaseModel

"""
solid-name: LegacyComparisonExecutionResult
solid-category: model
solid-spec: [SPEC-077]
solid-description: Carries the observed findings and elapsed time for an executed legacy comparison.
"""


@dataclass(frozen=True)
class LegacyComparisonExecutionResult:
    violations: list[BaseModel] | None
    elapsed_seconds: float
