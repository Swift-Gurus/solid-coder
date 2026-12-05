"""Runs selected MCP calls without blocking the request stream."""

from _thread import LockType
from collections.abc import Callable
from threading import Event, Thread

from rpc.rpc_dispatching import RpcDispatching
from stdio.request_cancellation import RequestCancellation

"""
solid-name: ConcurrentStdioRequests
solid-category: service
solid-spec: [SPEC-081]
solid-description: Dispatches long-lived MCP calls while processing incoming control requests and serializing response frames.
"""


class ConcurrentStdioRequests:
    def __init__(
        self,
        dispatcher: RpcDispatching,
        cancellation: RequestCancellation,
        pending_tool: str,
        lock: LockType,
        make_signal: Callable[[], Event],
        make_thread: Callable[..., Thread],
    ) -> None:
        self._dispatcher = dispatcher
        self._cancellation = cancellation
        self._pending_tool = pending_tool
        self._lock = lock
        self._make_signal = make_signal
        self._make_thread = make_thread
        self._active: dict[int | str, tuple[Thread, Event]] = {}
        self._cancelled: set[int | str] = set()

    def handle(self, message: dict, respond: Callable[[dict], None]) -> None:
        method = message.get("method", "")
        request_id = message.get("id")
        params = message.get("params", {})
        if method == "notifications/cancelled" and request_id is None:
            self._cancel(params.get("requestId"))
        elif (
            request_id is not None
            and method == "tools/call"
            and params.get("name") == self._pending_tool
        ):
            self._start(request_id, method, params, respond)
        else:
            response = self._dispatcher.dispatch(method, request_id, params)
            if response is not None:
                with self._lock:
                    respond(response)

    def close(self) -> None:
        with self._lock:
            running = tuple(self._active.values())
            for _, signal in running:
                signal.set()
        for thread, _ in running:
            thread.join()

    def _cancel(self, request_id: int | str | None) -> None:
        with self._lock:
            if request_id in self._active:
                self._cancelled.add(request_id)
                self._active[request_id][1].set()

    def _start(
        self, request_id: int | str, method: str, params: dict, respond: Callable
    ) -> None:
        signal = self._make_signal()
        thread = self._make_thread(
            target=self._run,
            args=(request_id, method, params, respond, signal),
        )
        with self._lock:
            if request_id in self._active:
                return
            self._active[request_id] = (thread, signal)
        thread.start()

    def _run(
        self,
        request_id: int | str,
        method: str,
        params: dict,
        respond: Callable,
        signal: Event,
    ) -> None:
        try:
            with self._cancellation.bind(signal):
                response = self._dispatcher.dispatch(method, request_id, params)
            with self._lock:
                if response is not None and request_id not in self._cancelled:
                    respond(response)
        finally:
            with self._lock:
                self._active.pop(request_id)
                self._cancelled.discard(request_id)
