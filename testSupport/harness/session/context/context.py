"""Delegates live-test context requests to injected capabilities."""

from collections.abc import Callable

from testSupport.harness.session.context.backend_selection import LiveBackendSelection
from testSupport.harness.session.context.context_reading import LiveTestContextReading

"""
solid-name: LiveTestContext
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Delegates caller identity, flow formatting and backend selection to injected capabilities.
"""


class LiveTestContext(LiveTestContextReading):
    def __init__(
        self,
        identity: Callable[[], str],
        instructions: Callable[[str, str, str, str], str],
        backend: Callable[[str], LiveBackendSelection],
    ) -> None:
        self._identity = identity
        self._instructions = instructions
        self._backend = backend

    def identity(self) -> str:
        return self._identity()

    def instructions(
        self, workflow_id: str, parameters_json: str, start_tool: str, next_tool: str
    ) -> str:
        return self._instructions(workflow_id, parameters_json, start_tool, next_tool)

    def backend(self, name: str) -> LiveBackendSelection:
        return self._backend(name)
