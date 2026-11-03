"""Selects configured live-session runners and flow tool names."""

from collections.abc import Callable, Mapping

from testSupport.harness.session.context.backend_selecting import LiveBackendSelecting
from testSupport.harness.session.context.backend_selection import LiveBackendSelection
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: LiveBackendSelector
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Selects the configured live-session runner and flow tool names for a named backend.
"""


class LiveBackendSelector(LiveBackendSelecting):
    def __init__(
        self,
        runners: Mapping[str, Callable[[], LiveSessionRunning]],
        prefixes: Mapping[str, str],
    ) -> None:
        self._runners = runners
        self._prefixes = prefixes

    def backend(self, name: str) -> LiveBackendSelection:
        prefix = self._prefixes[name]
        return LiveBackendSelection(
            self._runners[name](),
            "flow_start",
            "flow_next",
            prefix + "flow_start," + prefix + "flow_next",
        )
