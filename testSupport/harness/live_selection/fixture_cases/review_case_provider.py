"""Discovers rule-review invocations from fixture-owned expectations."""

from collections.abc import Iterable
from pathlib import Path

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.fixture_cases.review_cases_providing import (
    FixtureReviewCasesProviding,
)
from testSupport.harness.live_selection.live_review_case_creating import (
    LiveReviewCaseCreating,
)

"""
solid-name: FixtureReviewCaseProvider
solid-category: unit-test
solid-description: Discovers rule-review invocations from fixture-owned expectations.
"""


class FixtureReviewCaseProvider(FixtureReviewCasesProviding):
    def __init__(self, root: Path, factory: LiveReviewCaseCreating) -> None:
        self._root = root
        self._factory = factory

    def reviews(self, workflow: str | None = None) -> Iterable[LiveCaseDefinition]:
        owners = self._root / "testSupport/flow-engine/rules"
        for path in sorted(owners.glob("*/expectations/*")):
            if path.suffix not in {".json", ".yaml", ".yml"}:
                continue
            import yaml

            document = yaml.safe_load(path.read_text())
            for selected in document.get("live", {}):
                if workflow and selected != workflow:
                    continue
                sources = list(path.parent.parent.rglob(path.stem + ".swift"))
                if len(sources) != 1:
                    raise ValueError(
                        f"Expected one primary source for {path}: {sources}"
                    )
                yield self._factory.create((selected,), sources[0], (path,))
