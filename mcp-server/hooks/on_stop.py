"""
solid-description: Evaluates stop events and determines whether to allow or block the requested action.
solid-category: hook
"""

import argparse
import sys
from pathlib import Path
from typing import Protocol

_MCP_DIR = Path(__file__).resolve().parents[1]
_MCP_HEALTH = _MCP_DIR / "health"
for _d in (_MCP_DIR, _MCP_HEALTH, _MCP_HEALTH / "config"):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from diagnostics.logging_protocol import Logging
from diagnostics.stderr_logger import StderrLogger
from harness.serialization.json_loading import JsonLoading
from hooks.decision.hook_decision import HookDecision
from hooks.response.hook_responding import HookResponding
from hooks.support.hook_utils import ensure_on_path

"""
solid-name: StopEventReading
solid-category: abstraction
solid-description: Contract for reading Stop events.
"""


class StopEventReading(Protocol):
    """Narrow read protocol for the Stop event source."""

    def read(self) -> dict: ...


"""
solid-name: HookDispatching
solid-category: abstraction
solid-description: Contract for dispatching hook events.
"""


class HookDispatching(Protocol):
    """Narrow dispatch protocol for a Stop event gate."""

    def dispatch(self, event: dict) -> HookDecision: ...


"""
solid-name: EventSource
solid-category: abstraction
solid-description: Contract for reading event input.
"""


class EventSource(Protocol):
    """Protocol for reading raw event text."""

    def read(self) -> str: ...


_DEFAULT_LOGGER: Logging = StderrLogger()


"""
solid-name: HookEventReader
solid-category: service
solid-description: Reads and validates Stop-hook event input and reports malformed input safely.
"""


class HookEventReader:
    """Reads and parses a Claude Code Stop event from an injectable source."""

    def __init__(
        self,
        source: EventSource,
        parser: JsonLoading,
        logger: Logging = _DEFAULT_LOGGER,
    ) -> None:
        self._source = source
        self._parser = parser
        self._logger = logger

    def read(self) -> dict:
        raw = self._source.read()
        if not raw.strip():
            return {}
        try:
            parsed = self._parser.safe_load(raw)
        except ValueError:
            parsed = None
        if parsed is None:
            self._logger.log("on_stop: failed to parse Stop event: invalid JSON")
            return {}
        return parsed


def main(
    reader: StopEventReading, dispatcher: HookDispatching, responder: HookResponding
) -> None:
    """Dispatch a Stop event, then render the aggregated decision via the responder."""
    event = reader.read()
    decision = dispatcher.dispatch(event)
    if not decision.allow:
        responder.block(
            decision.reason or "Blocked.", decision.additional_context or ""
        )
    else:
        responder.allow(decision.additional_context or "")


if __name__ == "__main__":
    ensure_on_path(Path(__file__).resolve().parent)
    from harness.serialization.json_loading import JsonLoader
    from hooks.response.stop_hook_responder import StopHookResponder
    from pre_read_event_reader import PreReadEventReader
    from stop_hook_dispatcher_factory import StopHookDispatcherFactory

    arguments = argparse.ArgumentParser(description="Evaluate a Stop request.")
    arguments.add_argument("--run-id", default=None)
    run_id = arguments.parse_args().run_id
    stop_event = HookEventReader(source=sys.stdin, parser=JsonLoader()).read()
    stop_session_id = stop_event.get("session_id", "")
    main(
        reader=PreReadEventReader(stop_event),
        dispatcher=StopHookDispatcherFactory().make(stop_session_id, run_id),
        responder=StopHookResponder(),
    )
