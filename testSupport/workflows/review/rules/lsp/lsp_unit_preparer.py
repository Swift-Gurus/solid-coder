"""Prepares an LSP review unit from Swift source text."""

from pathlib import Path

from review.prepare_review_input import PrepareReviewInput
from review.prepare_review_operation_factory import PrepareReviewOperationFactory
from source.text_analysis_source import TextAnalysisSource

from testSupport.workflows.review.validation.prepared_rule_review_unit import (
    PreparedRuleReviewUnit,
)
from testSupport.workflows.review.validation.rule_review_unit_fixture import (
    RuleReviewUnitFixture,
)

"""
solid-name: LspUnitPreparer
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Analyzes Swift source text and prepares the review unit and source context parameters for one named type of an LSP review.
"""


class LspUnitPreparer:
    def __init__(self, project_root: Path) -> None:
        self._project_root = project_root

    def prepare(
        self, source: str, file_name: str, unit_names: set[str]
    ) -> PreparedRuleReviewUnit:
        prepared = (
            PrepareReviewOperationFactory()
            .make()
            .execute(
                PrepareReviewInput(
                    target=TextAnalysisSource(
                        text=source,
                        virtual_path=str(self._project_root / file_name),
                    ),
                )
            )
        )
        unit = next(unit for unit in prepared.units if unit.target.name in unit_names)
        return PreparedRuleReviewUnit(
            RuleReviewUnitFixture(unit.target.name, source),
            {
                "review_unit": unit.model_dump(mode="json"),
                "source_context": prepared.source_context.model_dump(mode="json"),
            },
        )
