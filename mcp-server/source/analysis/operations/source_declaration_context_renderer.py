from harness.template.template_value_rendering import TemplateValueRendering
from source.analysis.matching.source_declaration_members import SourceDeclarationMembers
from source.analysis.matching.source_member_contribution import SourceMemberContribution
from source.source_unit import SourceUnit
from source.source_unit_identity import SourceUnitIdentity

"""
solid-name: SourceDeclarationContextRenderer
solid-category: utility
solid-spec: [SPEC-057]
solid-description: Renders a selected definition header and eligible member source excerpts with stable identities and provenance, without exposing unrelated inventory content.
"""


class SourceDeclarationContextRenderer(
    TemplateValueRendering[SourceDeclarationMembers]
):
    def __init__(
        self,
        headers: TemplateValueRendering[SourceUnit],
        members: TemplateValueRendering[SourceMemberContribution],
    ) -> None:
        self._headers = headers
        self._members = members

    def render(self, value: SourceDeclarationMembers) -> str:
        definition = next(
            unit
            for analysis in value.inventory.analyses
            for unit in analysis.units
            if SourceUnitIdentity(
                source_identity=analysis.source_identity, unit_identity=unit.identity
            )
            == value.declaration
        )
        sections = [self._headers.render(definition)]
        sections.extend(
            self._members.render(contribution) for contribution in value.members
        )
        return "\n\n".join(sections)
