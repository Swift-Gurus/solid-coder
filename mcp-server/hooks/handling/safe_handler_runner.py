"""
solid-name: SafeHandlerRunner
solid-category: service
solid-description: Safely executes a hook handler without propagating exceptions.
solid-tags: [hook]
"""

from diagnostics.logging_protocol import Logging
from diagnostics.stderr_logger import StderrLogger
from hooks.decision.hook_decision import HookDecision
from hooks.handling.hook_handling import HookHandling

_DEFAULT_LOGGER: Logging = StderrLogger()


class SafeHandlerRunner:
    def __init__(self, logger: Logging = _DEFAULT_LOGGER) -> None:
        self._logger = logger

    def run(self, handler: HookHandling, event: dict) -> HookDecision:
        try:
            return handler.handle(event)
        except Exception as exc:  # noqa: BLE001 — Hook isolation logs arbitrary handler failures and preserves the explicit allow-continuation contract.
            self._logger.log(f"hook handler {handler!r} raised: {exc}")
            return HookDecision(allow=True)
