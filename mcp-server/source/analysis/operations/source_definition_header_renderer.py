from harness.template.template_value_rendering import TemplateValueRendering
from source.source_unit import SourceUnit

"""
solid-name: SourceDefinitionHeaderRenderer
solid-category: utility
solid-spec: [SPEC-079]
solid-description: Renders a source definition's kind, name, modifiers and inherited declarations.
"""


class SourceDefinitionHeaderRenderer(TemplateValueRendering[SourceUnit]):
    def render(self, definition: SourceUnit) -> str:
        sections = [f"Definition: {definition.kind.value} {definition.name}"]
        signature = definition.signature
        if signature.kind == "declaration":
            sections.append("Modifiers: " + " ".join(signature.modifiers))
            sections.append(
                "Inherited declarations: "
                + ", ".join(
                    " ".join(reference.tokens)
                    for reference in signature.inherited_types
                )
            )
        return "\n\n".join(sections)
