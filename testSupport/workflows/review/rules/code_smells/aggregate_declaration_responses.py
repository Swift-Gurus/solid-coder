"""Builds fake declaration classifications for aggregate Code Smells runs."""

from source.analysis.declarations.source_declaration_selection_result import (
    SourceDeclarationSelectionResult,
)

from testSupport.workflows.review.rules.code_smells.aggregate_run_events import (
    AggregateRunEvents,
)

"""
solid-name: AggregateDeclarationResponses
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Builds the fake model reply that classifies every source-selected declaration of an aggregate Code Smells run as independent.
"""


class AggregateDeclarationResponses:
    def __init__(self, events: AggregateRunEvents) -> None:
        self._events = events

    def response(self) -> dict:
        selected = next(
            event
            for event in self._events.read()
            if event.get("event") == "step_completed"
            and event.get("local_step_id") == "select_declarations"
        )
        declarations = SourceDeclarationSelectionResult.model_validate(
            selected["outputs"]
        ).declarations
        return {
            "file_context": {
                "is_build_dsl": False,
                "additional_info": {
                    "reasoning": "Application source.",
                    "evidence": "ReportComposer",
                },
            },
            "classifications": [
                {
                    "kind": "independent",
                    "declaration_id": entry.identity,
                    "has_business_logic": entry.unit.name == "compose",
                    "additional_info": {
                        "reasoning": "Independent declaration.",
                        "evidence": entry.unit.name,
                    },
                }
                for entry in declarations
            ],
        }
