"""Selects existing live invocations through focused discovery capabilities."""

from pathlib import Path

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.catalog_components import (
    LiveCaseCatalogComponents,
)
from testSupport.harness.live_selection.catalog_components_factory import (
    LiveCaseCatalogComponentsFactory,
)
from testSupport.harness.live_selection.category import CATEGORIES, category_of  # noqa: F401 — public imports.
from testSupport.harness.live_selection.review_case_factory import LiveReviewCaseFactory
from testSupport.harness.principle.interfaces import ModelProfileLoading

"""
solid-name: LiveCaseCatalog
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Selects live review and protocol invocations from fixture-owned expectations and explicit selections.
"""


class LiveCaseCatalog:
    def __init__(
        self,
        root: Path,
        profiles: ModelProfileLoading,
        review_factory: LiveReviewCaseFactory | None = None,
        components: LiveCaseCatalogComponents | None = None,
    ) -> None:
        self._components = (
            components
            if components is not None
            else LiveCaseCatalogComponentsFactory().make(root, profiles, review_factory)
        )

    @property
    def root(self) -> Path:
        return self._components.root

    @property
    def profiles(self) -> ModelProfileLoading:
        return self._components.profiles

    @property
    def review_factory(self) -> LiveReviewCaseFactory:
        return self._components.review_factory

    def cases(
        self, category: str, backend: str, workflow: str | None = None
    ) -> list[LiveCaseDefinition]:
        if category == "live_rule_debug":
            return list(self._components.reviews.reviews(workflow))
        if category == "live_gate":
            return list(self._components.gates.gates())
        found = self._components.configured.read(category, backend, workflow)
        if category == "live_protocol_debug" and not workflow:
            if backend == "codex":
                found.update(
                    (case.id, case)
                    for case in self._components.gates.gates(parallel=True)
                )
            flat = self._components.gate_factory.gate(
                "workflow",
                Path("testSupport/shared/review-comparison/fixture-1.swift"),
                Path("testSupport/shared/review-comparison/gate-expectation.json"),
                "flat_array",
            )
            found[flat.id] = flat
            stop = self._components.stop.create(backend)
            if stop is not None:
                found[stop.id] = stop
        for key, case in self._components.discovered.read(
            category, backend, workflow
        ).items():
            found.setdefault(key, case)
        return list(found.values())

    def default_cases(self, backend: str) -> list[LiveCaseDefinition]:
        cases = list(self._components.gates.gates())
        stop = self._components.stop.create(backend)
        if stop is not None:
            cases.append(stop)
        return cases
