"""Typed responsibilities used by live case selection."""

from dataclasses import dataclass
from pathlib import Path

from testSupport.harness.live_selection.defaults.default_case_creating import (
    DefaultLiveCaseCreating,
)
from testSupport.harness.live_selection.discovery.case_entries_reading import (
    LiveCaseEntriesReading,
)
from testSupport.harness.live_selection.fixture_cases.gate_cases_providing import (
    FixtureGateCasesProviding,
)
from testSupport.harness.live_selection.fixture_cases.review_cases_providing import (
    FixtureReviewCasesProviding,
)
from testSupport.harness.live_selection.live_gate_case_creating import (
    LiveGateCaseCreating,
)
from testSupport.harness.live_selection.review_case_factory import LiveReviewCaseFactory
from testSupport.harness.principle.interfaces import ModelProfileLoading

"""
solid-name: LiveCaseCatalogComponents
solid-category: unit-test
solid-description: Describes the capabilities used for live case selection.
"""


@dataclass(frozen=True)
class LiveCaseCatalogComponents:
    root: Path
    profiles: ModelProfileLoading
    review_factory: LiveReviewCaseFactory
    gate_factory: LiveGateCaseCreating
    configured: LiveCaseEntriesReading
    discovered: LiveCaseEntriesReading
    reviews: FixtureReviewCasesProviding
    gates: FixtureGateCasesProviding
    stop: DefaultLiveCaseCreating
