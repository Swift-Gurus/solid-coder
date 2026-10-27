"""
solid-description: Contract for components that need to log, allow, or block operations.
solid-category: abstraction
"""

from typing import Protocol

from diagnostics.logging_protocol import Logging
from hooks.response.hook_responding import HookResponding

"""
solid-name: GateHandling
solid-category: abstraction
solid-description: Contract for logging, retaining review warnings, and allowing or blocking hook operations.
"""


class GateHandling(Logging, HookResponding, Protocol):
    """Narrow gate protocol for components that need to log, allow, or block.

    Kept distinct from its sole production conformer (HookGate) so gate/
    consumers (GateOrchestrator, WriteGateCoordinator, SafeHealthChecker, ...)
    and their tests can depend on and inject any duck-typed gate — including
    test fakes — without coupling to the concrete HookGate facade.
    """

    def warn(self, message: str) -> None:
        """Retain context without authorizing or terminating a write."""
        ...
