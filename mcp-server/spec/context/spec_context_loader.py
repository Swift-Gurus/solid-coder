"""Coordinates loading of readable specification ancestry context."""

from spec.context.spec_ancestry_retrieving import SpecAncestryRetrieving
from spec.context.spec_context_rendering import SpecContextRendering

"""
solid-name: SpecContextLoader
solid-category: service
solid-description: Coordinates retrieval and rendering of specification ancestry context.
"""


class SpecContextLoader:
    def __init__(
        self,
        retriever: SpecAncestryRetrieving,
        renderer: SpecContextRendering,
    ) -> None:
        self._retriever = retriever
        self._renderer = renderer

    def load(
        self,
        spec: str | None = None,
        blocked: bool = False,
        specs_root: str | None = None,
    ) -> str:
        if not spec:
            raise ValueError("--spec is required")
        specs = self._retriever.retrieve(spec, blocked, specs_root)
        return self._renderer.render(spec, specs)
