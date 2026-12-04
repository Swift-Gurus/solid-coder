"""Retrieves specification ancestry through the spec query capability."""

from collections.abc import Callable
from typing import Protocol

from spec.context.spec_ancestry_retrieving import SpecAncestryRetrieving

"""
solid-name: SpecAncestryQuerying
solid-category: abstraction
solid-description: Contract for querying ancestor records for a specification.
"""


class SpecAncestryQuerying(Protocol):
    def __call__(
        self, spec_number: str, blocked: bool, specs_root: str | None
    ) -> list[dict]: ...


"""
solid-name: SpecAncestryRetriever
solid-category: boundary-adapter
solid-description: Retrieves specification ancestry records from the configured query capability.
"""


class SpecAncestryRetriever(SpecAncestryRetrieving):
    def __init__(
        self,
        query: SpecAncestryQuerying,
        read_text: Callable[[str], str],
    ) -> None:
        self._query = query
        self._read_text = read_text

    def retrieve(
        self, spec_number: str, blocked: bool, specs_root: str | None
    ) -> list[dict]:
        specs = self._query(spec_number, blocked, specs_root)
        return [{**spec, "content": self._content(spec)} for spec in specs]

    def _content(self, spec: dict) -> str:
        if spec.get("content"):
            return spec["content"].strip()
        path = spec.get("path")
        if not path:
            return ""
        try:
            return self._read_text(path).strip()
        except (OSError, UnicodeError) as error:
            return f"(Could not read: {error})"
