"""
solid-name: StdioMessageTransportRunner
solid-category: service
solid-description: Processes RPC messages and sends responses.
"""

from rpc.rpc_dispatching import RpcDispatching
from stdio.concurrent_stdio_requests import ConcurrentStdioRequests
from stdio.framing.transport_format_detecting import TransportFormatDetecting
from stdio.incoming.incoming_message_reading import IncomingMessageReading
from stdio.message_transport_running import MessageTransportRunning
from stdio.outgoing.outgoing_message_factory import OutgoingMessageFactorying
from stdio.outgoing.outgoing_message_writing import OutgoingMessageWriting
from stdio.outgoing.stdout_sink import StdoutSink


class StdioMessageTransportRunner(MessageTransportRunning):
    def __init__(
        self,
        incoming: IncomingMessageReading,
        stdout: StdoutSink,
        format_detector: TransportFormatDetecting,
        dispatcher: RpcDispatching,
        outgoing_factory: OutgoingMessageFactorying,
        concurrent_requests: ConcurrentStdioRequests | None = None,
    ) -> None:
        self._incoming = incoming
        self._stdout = stdout
        self._format_detector = format_detector
        self._dispatcher = dispatcher
        self._outgoing_factory = outgoing_factory
        self._concurrent_requests = concurrent_requests
        self._outgoing: OutgoingMessageWriting | None = None

    def run(self) -> None:
        try:
            self._receive()
        finally:
            if self._concurrent_requests is not None:
                self._concurrent_requests.close()

    def _receive(self) -> None:
        while True:
            msg = self._incoming.read_message()
            if msg is None:
                break
            self._ensure_outgoing()
            if self._concurrent_requests is not None:
                self._concurrent_requests.handle(msg, self._write)
                continue
            response = self._dispatcher.dispatch(
                msg.get("method", ""), msg.get("id"), msg.get("params", {})
            )
            if response is not None:
                self._write(response)

    def _write(self, response: dict) -> None:
        if self._outgoing is not None:
            self._outgoing.write_message(response)

    def _ensure_outgoing(self) -> None:
        if self._outgoing is not None:
            return
        first_byte = getattr(self._incoming, "detected_first_byte", None)
        if first_byte is None:
            return
        self._outgoing = self._outgoing_factory.create(
            self._stdout, self._format_detector, first_byte
        )
