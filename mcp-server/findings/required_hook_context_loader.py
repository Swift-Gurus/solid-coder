"""Requires authoritative context for health-check submissions."""

from findings.hook_context import HookContext
from findings.invalid_hook_context_error import InvalidHookContextError
from findings.requested_hook_context_loading import RequestedHookContextLoading

"""
solid-name: RequiredHookContextLoader
solid-category: service
solid-description: Requires a valid review context owned by the requested submission directory.
"""


class RequiredHookContextLoader(RequestedHookContextLoading):
    def __init__(self, loader: RequestedHookContextLoading) -> None:
        self._loader = loader

    def load(self, output_dir: str) -> HookContext:
        context = self._loader.load(output_dir)
        if context is None:
            raise InvalidHookContextError(output_dir)
        return context
