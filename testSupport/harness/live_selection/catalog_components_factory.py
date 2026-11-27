"""Assembles focused discovery capabilities for live case selection."""

from pathlib import Path

from harness.serialization.json_loading import JsonLoader
from harness.workflow.workflow_catalog_factory import WorkflowCatalogFactory

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_review.gate.live_gate_case_factory import (
    LiveGateCaseFactory,
)
from testSupport.harness.live_selection.catalog_components import (
    LiveCaseCatalogComponents,
)
from testSupport.harness.live_selection.defaults.production_stop_case_factory import (
    ProductionStopCaseDefinitionFactory,
)
from testSupport.harness.live_selection.discovery.configured_case_reader import (
    ConfiguredLiveCaseReader,
)
from testSupport.harness.live_selection.discovery.dynamic_case_reader import (
    DynamicLiveCaseReader,
)
from testSupport.harness.live_selection.discovery.module_loader import LiveModuleLoader
from testSupport.harness.live_selection.fixture_cases.gate_case_provider import (
    FixtureGateCaseProvider,
)
from testSupport.harness.live_selection.fixture_cases.review_case_provider import (
    FixtureReviewCaseProvider,
)
from testSupport.harness.live_selection.review_case_factory import LiveReviewCaseFactory
from testSupport.harness.principle.interfaces import ModelProfileLoading

"""
solid-name: LiveCaseCatalogComponentsFactory
solid-category: unit-test
solid-description: Constructs live case selection capabilities.
"""


class LiveCaseCatalogComponentsFactory:
    def make(
        self,
        root: Path,
        profiles: ModelProfileLoading,
        review_factory: LiveReviewCaseFactory | None = None,
    ) -> LiveCaseCatalogComponents:
        reviews = review_factory or LiveReviewCaseFactory(
            root,
            LiveGateCaseFactory(root).create,
            LiveReviewExpectationLoader().load,
            WorkflowCatalogFactory().make().catalog([str(root / "workflows")]).find,
        )
        modules = LiveModuleLoader(root)
        return LiveCaseCatalogComponents(
            root=root,
            profiles=profiles,
            review_factory=reviews,
            gate_factory=reviews,
            configured=ConfiguredLiveCaseReader(root, modules, JsonLoader()),
            discovered=DynamicLiveCaseReader(root, profiles, modules),
            reviews=FixtureReviewCaseProvider(root, reviews),
            gates=FixtureGateCaseProvider(reviews),
            stop=ProductionStopCaseDefinitionFactory(modules),
        )
