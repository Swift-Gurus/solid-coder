"""Binds a cancellation signal to the current MCP request."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Event

"""
solid-name: RequestCancellation
solid-category: service
solid-spec: [SPEC-081]
solid-description: Carries a request's disconnect and cancellation signal through its handlers.
"""


class RequestCancellation:
    def __init__(
        self,
        signal: ContextVar[Event | None],
        delay: Callable[[float], None],
    ) -> None:
        self._signal = signal
        self._delay = delay

    @contextmanager
    def bind(self, signal: Event) -> Iterator[None]:
        token = self._signal.set(signal)
        try:
            yield
        finally:
            self._signal.reset(token)

    def wait(self, timeout: float) -> bool:
        signal = self._signal.get()
        if signal is not None:
            return signal.wait(timeout)
        self._delay(timeout)
        return False
