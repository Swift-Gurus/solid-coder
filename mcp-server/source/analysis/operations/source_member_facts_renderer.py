from harness.template.template_value_rendering import TemplateValueRendering
from source.analysis.matching.source_member_contribution import SourceMemberContribution

"""
solid-name: SourceMemberFactsRenderer
solid-category: utility
solid-spec: [SPEC-079]
solid-description: Renders a source member's identity, location, role and executable code.
"""


class SourceMemberFactsRenderer(TemplateValueRendering[SourceMemberContribution]):
    def render(self, value: SourceMemberContribution) -> str:
        member = value.reference.member
        return (
            f"Member: {member.identity}\n"
            f"Source: {value.reference.owner.source_identity}:{member.span.start}-{member.span.end}\n"
            f"Role: {value.role.value}\n{member.code}"
        )
