"""Carries explicit include-site execution into delegated group targets."""

from harness.include.include_resolution import IncludeResolution
from harness.include.include_resolution_merging import IncludeResolutionMerging
from harness.include.include_source import IncludeSource

"""
solid-name: DelegatedIncludeResolutionMerger
solid-category: decorator
solid-spec: [SPEC-080]
solid-description: Assigns the caller's explicit execution mode to a delegated include before merging its alias group.
"""


class DelegatedIncludeResolutionMerger(IncludeResolutionMerging):
    def __init__(self, delegate: IncludeResolutionMerging) -> None:
        self._delegate = delegate

    def append_step(
        self, resolution: IncludeResolution, step: dict
    ) -> IncludeResolution:
        return self._delegate.append_step(resolution, step)

    def merge(
        self,
        resolution: IncludeResolution,
        source: IncludeSource,
        nested: IncludeResolution,
    ) -> IncludeResolution:
        target = source.delegation
        override = source.runtime.execution_override
        if target is not None and override is not None:
            source = source.with_delegation(target.with_execution_override(override))
        return self._delegate.merge(resolution, source, nested)
