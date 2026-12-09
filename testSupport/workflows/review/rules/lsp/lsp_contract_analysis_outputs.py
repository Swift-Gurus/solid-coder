"""Builds fake LSP substitutability analyses from prepared contract members."""

from testSupport.workflows.review.rules.lsp.lsp_contract_members_reader import (
    LspContractMembersReader,
)

"""
solid-name: LspContractAnalysisOutputs
solid-category: unit-test
solid-spec: [SPEC-083]
solid-description: Builds the fake substitutability analysis that classifies each prepared contract member as meaningful or fatal.
"""


class LspContractAnalysisOutputs:
    def __init__(self, members: LspContractMembersReader, unit_name: str) -> None:
        self._members = members
        self._unit_name = unit_name

    def output(self, run_id: str) -> dict:
        return {
            "has_inheritance": False,
            "relationship_terms": [self._unit_name],
            "contract_implementations": [
                {
                    "member": member.identity,
                    "classification": "FATAL"
                    if member.name == "seek"
                    else "MEANINGFUL",
                    "evidence": member.code,
                }
                for member in self._members.read(run_id).members
            ],
        }
