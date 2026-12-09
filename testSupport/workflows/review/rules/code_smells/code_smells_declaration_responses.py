"""Builds fake Code Smells declaration classification replies."""

from testSupport.workflows.review.rules.code_smells.selected_declaration_reader import (
    SelectedDeclarationReader,
)

"""
solid-name: CodeSmellsDeclarationResponses
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Builds the fake model reply that classifies every source-selected declaration of a Code Smells run as independent.
"""


class CodeSmellsDeclarationResponses:
    def __init__(self, declarations: SelectedDeclarationReader, unit_name: str) -> None:
        self._declarations = declarations
        self._unit_name = unit_name

    def response(self, run_id: str) -> dict:
        return {
            "file_context": {
                "is_build_dsl": False,
                "additional_info": {
                    "reasoning": "Application source.",
                    "evidence": self._unit_name,
                },
            },
            "classifications": [
                {
                    "kind": "independent",
                    "declaration_id": entry.identity,
                    "has_business_logic": entry.unit.name == "compose",
                    "additional_info": {
                        "reasoning": "Independent source declaration.",
                        "evidence": entry.unit.name,
                    },
                }
                for entry in self._declarations.read(run_id).declarations
            ],
        }
